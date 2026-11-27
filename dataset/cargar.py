"""Carga un NDJSON verificado en una base de ensayo usando el cliente de la Mac."""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from workloads.conexion import MOTORES, WORKLOADS, conectar, leer_sql

TAMANO_LOTE = 500


def leer_dataset(directorio):
    manifiesto = json.loads((directorio / "manifiesto.json").read_bytes())
    archivo = directorio / "visitas.ndjson"
    contenido = archivo.read_bytes()
    huella = hashlib.sha256(contenido).hexdigest()
    if huella != manifiesto["sha256"] or len(contenido) != manifiesto["bytes_ndjson"]:
        raise ValueError("El NDJSON difiere del manifiesto.")
    filas = [json.loads(linea) for linea in contenido.splitlines()]
    ids = sorted(fila["_id"] for fila in filas)
    if len(ids) != manifiesto["documentos"] or len(set(ids)) != len(ids):
        raise ValueError("El conteo o los ID del NDJSON son inválidos.")
    for fila in filas:
        fecha = datetime.strptime(fila["fecha"], "%Y-%m-%dT%H:%M:%SZ")
        if fecha.strftime("%Y-%m-%dT%H:%M:%SZ") != fila["fecha"]:
            raise ValueError("La fecha debe estar en formato ISO UTC canónico.")
    return manifiesto, filas, ids


def cargar_mongo(base, filas, ids, huella):
    if "visitas" in base.list_collection_names():
        raise ValueError(
            "La colección visitas ya existe. Usa una base de ensayo vacía."
        )
    # La descripción vincula la colección al archivo sin añadir campos a las visitas.
    temporal = base.create_collection(
        f"visitas_carga_{uuid4().hex}",
        validator={"$jsonSchema": {"bsonType": "object", "description": huella}},
    )
    try:
        for extremo in range(0, len(filas), TAMANO_LOTE):
            lote = filas[extremo : extremo + TAMANO_LOTE]
            temporal.insert_many(
                [
                    {
                        **fila,
                        "fecha": datetime.fromisoformat(fila["fecha"]).astimezone(UTC),
                    }
                    for fila in lote
                ],
                ordered=True,
            )
        indices = json.loads((WORKLOADS / "mongo" / "indices.json").read_bytes())
        temporal.create_index(
            [tuple(indice) for indice in indices], name="visitas_estado_fecha"
        )
        ids_cargados = [
            fila["_id"] for fila in temporal.find({}, {"_id": 1}).sort("_id")
        ]
        if ids_cargados != ids:
            raise ValueError("Los ID de MongoDB difieren del NDJSON.")
        stats = base.command("collStats", temporal.name)
        temporal.rename("visitas", dropTarget=False)
    except Exception:
        temporal.drop()
        raise
    return {
        "datos_bytes": stats["storageSize"],
        "indices_bytes": stats["totalIndexSize"],
        "total_bytes": stats["storageSize"] + stats["totalIndexSize"],
        "metodo_bytes": "collStats.storageSize + totalIndexSize",
    }


def cargar_postgres(cx, filas, ids, huella):
    from psycopg import sql
    from psycopg.types.json import Jsonb

    with cx.cursor() as cur:
        cur.execute(leer_sql("schema.sql"))
        with cur.copy("COPY visitas (documento) FROM STDIN") as carga:
            for fila in filas:
                carga.write_row((Jsonb(fila),))
        cur.execute(leer_sql("indices.sql"))
        cur.execute(
            sql.SQL("COMMENT ON TABLE visitas IS {}").format(sql.Literal(huella))
        )
        cur.execute("ANALYZE visitas")
        cur.execute("SELECT id FROM visitas ORDER BY id")
        if [fila["id"] for fila in cur] != ids:
            raise ValueError("Los ID de PostgreSQL difieren del NDJSON.")
        cur.execute("""
            SELECT pg_table_size('visitas') AS datos_bytes,
                   pg_indexes_size('visitas') AS indices_bytes,
                   pg_total_relation_size('visitas') AS total_bytes
        """)
        bytes_almacenados = cur.fetchone()
    cx.commit()
    return {
        **bytes_almacenados,
        "metodo_bytes": "pg_total_relation_size (tabla, índices y TOAST)",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", choices=MOTORES)
    parser.add_argument(
        "dataset", type=Path, help="Directorio con el NDJSON y el manifiesto."
    )
    parser.add_argument("--base", required=True)
    args = parser.parse_args()
    manifiesto, filas, ids = leer_dataset(args.dataset)
    huella = manifiesto["sha256"]
    dataset_id = manifiesto["dataset_id"]
    esperado = {
        "q1_grupos": [
            [grupo["anio"], grupo["farmaco"], grupo["medicamentos"]]
            for grupo in manifiesto["q1"]["grupos"]
        ],
        "q2_filas": min(1000, manifiesto["q2"]["visitas_candidatas"]),
    }
    with conectar(args.motor, args.base) as base:
        inicio = perf_counter()
        cargar = cargar_mongo if args.motor == "mongo" else cargar_postgres
        almacenamiento = cargar(base, filas, ids, huella)
        segundos = perf_counter() - inicio
    print(
        json.dumps(
            {
                "motor": args.motor,
                "base": args.base,
                "dataset_id": dataset_id,
                "dataset_sha256": huella,
                "documentos": len(ids),
                "esperado": esperado,
                "segundos_carga_y_verificacion": segundos,
                **almacenamiento,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
