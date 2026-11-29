"""Captura las consultas y compara sus resultados canónicos en la Mac."""

import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path

from workloads.conexion import MOTORES, WORKLOADS, conectar, leer_sql

CONSULTAS = ("q1", "q2")
PRECISION_PROMEDIO = Decimal("0.000000001")
PERMITIR_DISCO_MONGO = True


def verificar_origen_mongo(base, huella, documentos):
    coleccion = base.visitas
    esquema = coleccion.options()["validator"]["$jsonSchema"]
    if esquema["description"] != huella or coleccion.count_documents({}) != documentos:
        raise ValueError("La colección activa difiere del registro de carga.")
    return coleccion


def verificar_origen_postgres(cur, huella, documentos):
    cur.execute(
        "SELECT obj_description('visitas'::regclass) AS sha, count(*) AS documentos FROM visitas"
    )
    if cur.fetchone() != {"sha": huella, "documentos": documentos}:
        raise ValueError("La tabla activa difiere del registro de carga.")


def capturar_mongo(base, huella, documentos):
    from bson import json_util

    coleccion = verificar_origen_mongo(base, huella, documentos)
    consultas = {}
    for nombre in CONSULTAS:
        pipeline = json_util.loads(
            (WORKLOADS / "mongo" / f"{nombre}.json").read_text(encoding="utf-8")
        )
        filas = list(coleccion.aggregate(pipeline, allowDiskUse=PERMITIR_DISCO_MONGO))
        plan = base.command(
            "explain",
            {
                "aggregate": "visitas",
                "pipeline": pipeline,
                "cursor": {},
                "allowDiskUse": PERMITIR_DISCO_MONGO,
            },
            verbosity="executionStats",
        )
        consultas[nombre] = canonizar(nombre, filas, plan)
    configuracion = base.client.admin.command("getCmdLineOpts")["parsed"]
    wiredtiger = (
        configuracion.get("storage", {}).get("wiredTiger", {}).get("engineConfig", {})
    )
    return consultas, {
        "version": base.command("buildInfo")["version"],
        "allowDiskUse": PERMITIR_DISCO_MONGO,
        "wiredTiger_cacheSizeGB": wiredtiger.get("cacheSizeGB"),
    }


def capturar_postgres(cx, huella, documentos):
    consultas = {}
    with cx.cursor() as cur:
        verificar_origen_postgres(cur, huella, documentos)
        for nombre in CONSULTAS:
            sql = leer_sql(f"{nombre}.sql")
            cur.execute(sql)
            filas = cur.fetchall()
            cur.execute("EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON) " + sql)
            plan = cur.fetchone()["QUERY PLAN"]
            consultas[nombre] = canonizar(nombre, filas, plan)
        cur.execute("""
            SELECT name, setting, unit FROM pg_settings
            WHERE name IN ('server_version', 'work_mem', 'shared_buffers',
                           'hash_mem_multiplier', 'temp_file_limit', 'temp_buffers',
                           'max_connections', 'max_parallel_workers_per_gather', 'jit')
            ORDER BY name
        """)
        configuracion = {
            fila["name"]: {"valor": fila["setting"], "unidad": fila["unit"]}
            for fila in cur
        }
    return consultas, configuracion


def canonizar(nombre, filas, plan):
    if nombre == "q1":
        resultado = []
        for fila in filas:
            promedio_exacto = Decimal(fila["suma"]) / fila["conteo"]
            if (
                abs(Decimal(str(fila["promedio"])) - promedio_exacto)
                > PRECISION_PROMEDIO
            ):
                raise ValueError(
                    f"Promedio fuera de tolerancia en el grupo {(fila['anio'], fila['farmaco'])}."
                )
            resultado.append(
                {
                    **fila,
                    "promedio": format(
                        promedio_exacto.quantize(PRECISION_PROMEDIO), "f"
                    ),
                }
            )
    else:
        # Conservar el orden devuelto por el motor, incluido el desempate.
        resultado = []
        for fila in filas:
            imc = None if fila.get("imc") is None else Decimal(str(fila["imc"]))
            if imc is not None and imc != imc.quantize(Decimal("0.1")):
                raise ValueError(
                    f"IMC fuera de la precisión del esquema en la visita {fila['_id']}."
                )
            resultado.append(
                {"_id": fila["_id"], "imc": None if imc is None else format(imc, ".1f")}
            )

    return {
        "filas": len(resultado),
        "sha256": hash_resultado(resultado),
        "resultado": resultado,
        "plan": plan,
    }


def hash_resultado(resultado):
    contenido = json.dumps(
        resultado, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()
    return hashlib.sha256(contenido).hexdigest()


def validar(consultas, esperado):
    for nombre in CONSULTAS:
        consulta = consultas[nombre]
        resultado = consulta["resultado"]
        if (
            len(resultado) != consulta["filas"]
            or hash_resultado(resultado) != consulta["sha256"]
        ):
            raise ValueError(f"El conteo o el hash de {nombre} difieren de su captura.")
    grupos = [
        [fila["anio"], fila["farmaco"], fila["conteo"]]
        for fila in consultas["q1"]["resultado"]
    ]
    if grupos != esperado["q1_grupos"]:
        raise ValueError("Los grupos o conteos de Q1 difieren del manifiesto.")
    if consultas["q2"]["filas"] != esperado["q2_filas"]:
        raise ValueError("El número de filas de Q2 difiere del manifiesto.")


def capturar(ruta):
    carga = json.loads(ruta.read_bytes())
    motor = carga["motor"]
    if motor not in MOTORES:
        raise ValueError("Motor desconocido en el registro de carga.")
    with conectar(motor, carga["base"]) as base:
        ejecutar = capturar_mongo if motor == "mongo" else capturar_postgres
        consultas, configuracion = ejecutar(
            base, carga["dataset_sha256"], carga["documentos"]
        )
    validar(consultas, carga["esperado"])
    return {**carga, "configuracion": configuracion, "consultas": consultas}


def comparar(ruta_a, ruta_b):
    a = json.loads(ruta_a.read_bytes())
    b = json.loads(ruta_b.read_bytes())
    if {a["motor"], b["motor"]} != set(MOTORES):
        raise ValueError("Se necesitan resultados de un motor de cada tipo.")
    for campo in ("dataset_id", "dataset_sha256", "documentos", "esperado"):
        if a[campo] != b[campo]:
            raise ValueError(f"Resultados de datasets distintos. Difiere {campo}.")
    validar(a["consultas"], a["esperado"])
    validar(b["consultas"], b["esperado"])
    coincidencias = {}
    for nombre in CONSULTAS:
        consulta_a = a["consultas"][nombre]
        consulta_b = b["consultas"][nombre]
        if (
            consulta_a["sha256"] != consulta_b["sha256"]
            or consulta_a["resultado"] != consulta_b["resultado"]
        ):
            raise ValueError(f"Difieren los resultados de {nombre}.")
        coincidencias[nombre] = {
            clave: consulta_a[clave] for clave in ("filas", "sha256")
        }
    return {"dataset_sha256": a["dataset_sha256"], "coincidencias": coincidencias}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_subparsers(dest="operacion", required=True)
    opciones.add_parser(
        "capturar", help="Ejecuta las consultas y captura sus planes."
    ).add_argument("carga", type=Path)
    comparador = opciones.add_parser(
        "comparar", help="Compara las salidas de ambos motores."
    )
    comparador.add_argument("resultado_a", type=Path)
    comparador.add_argument("resultado_b", type=Path)
    args = parser.parse_args()
    if args.operacion == "capturar":
        resultado = capturar(args.carga)
    else:
        resultado = comparar(args.resultado_a, args.resultado_b)
    print(json.dumps(resultado, default=str, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
