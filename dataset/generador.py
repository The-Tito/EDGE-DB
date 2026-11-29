"""Genera los tamaños progresivos de visitas definidos en ADR-008."""

import argparse
import hashlib
import json
import platform
from collections import Counter
from datetime import UTC, datetime, timedelta
from filecmp import cmp
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

VERSION = 1
SEMILLA = 20261127
TAMANOS = (1_000, 5_000, 10_000, 25_000, 50_000)
INICIO = datetime(2023, 1, 1, tzinfo=UTC)
FIN = datetime(2027, 1, 1, tzinfo=UTC)
INICIO_Q2 = datetime(2026, 1, 1, tzinfo=UTC)
MINIMO_DIAS_Q1 = 60
FARMACOS = tuple(f"M{numero:02d}" for numero in range(1, 13))
CANTIDADES_MEDICAMENTOS = (0, 1, 2, 3, 3, 4, 5, 6)


def iso_utc(fecha):
    return fecha.isoformat(timespec="seconds").replace("+00:00", "Z")


def generar_paciente(datos, paciente_id, primera_visita, cantidad):
    """Genera un historial sintético con altura fija y fechas distintas."""
    altura_cm = datos.randint(145, 195)
    peso_base_decikg = datos.randint(850, 1_450)
    dias = sorted(datos.sample(range((FIN - INICIO).days), cantidad))

    for visita_id, dia in enumerate(dias, start=primera_visita):
        fecha = INICIO + timedelta(days=dia, seconds=datos.randrange(86_400))
        peso_decikg = peso_base_decikg + datos.randint(-60, 60)
        altura_cuadrada = altura_cm**2
        imc_decimas = (peso_decikg * 10_000 + altura_cuadrada // 2) // altura_cuadrada
        estado = "cerrada" if datos.randrange(4) else "abierta"
        cantidad_medicamentos = datos.choice(CANTIDADES_MEDICAMENTOS)
        medicamentos = [
            {
                "farmaco": farmaco,
                "duracion_dias": datos.randint(15, 120),
                "dosis_mg": datos.choice((5, 10, 20, 25, 50, 100)),
                "tomas_por_dia": datos.randint(1, 3),
            }
            for farmaco in datos.sample(FARMACOS, cantidad_medicamentos)
        ]
        yield {
            "_id": visita_id,
            "paciente_id": paciente_id,
            "fecha": iso_utc(fecha),
            "estado": estado,
            "estudios": [
                {
                    "tipo": "presion_arterial",
                    "mediciones": {
                        "presion": {
                            "sistolica": datos.randint(105, 155),
                            "diastolica": datos.randint(60, 95),
                        },
                    },
                },
            ],
            "resumen": {
                "altura_cm": altura_cm,
                "peso_kg": peso_decikg / 10,
                "imc": imc_decimas / 10,
            },
            "medicamentos": medicamentos,
        }


def generar_tamanos(semilla, seleccion, cortes=TAMANOS):
    historiales = Random(f"historiales:{semilla}")
    datos = Random(f"datos:{semilla}")
    orden = Random(f"orden:{semilla}")
    ultimo = max(seleccion)
    visitas = []
    paciente_id = 0
    ajustes = 0

    for corte in cortes:
        tramo = []
        restantes = corte - len(visitas)
        while restantes:
            paciente_id += 1
            previsto = historiales.randint(1, 5)
            cantidad = min(previsto, restantes)
            ajustes += cantidad != previsto
            primer_id = len(visitas) + len(tramo) + 1
            tramo.extend(generar_paciente(datos, paciente_id, primer_id, cantidad))
            restantes -= cantidad

        orden.shuffle(tramo)
        visitas.extend(tramo)
        if corte in seleccion:
            yield corte, visitas, ajustes
        if corte == ultimo:
            break


def resumen(visitas, ajustes):
    visitas_por_paciente = Counter()
    visitas_por_mes = Counter()
    visitas_por_anio = Counter()
    medicamentos_por_visita = Counter()
    grupos_q1 = Counter()
    candidatos_q2 = 0
    total_medicamentos = 0
    inicio_q2, fin_q2 = iso_utc(INICIO_Q2), iso_utc(FIN)

    for visita in visitas:
        fecha = visita["fecha"]
        anio = fecha[:4]
        visitas_por_paciente[visita["paciente_id"]] += 1
        visitas_por_mes[fecha[:7]] += 1
        visitas_por_anio[anio] += 1
        medicamentos = visita["medicamentos"]
        medicamentos_por_visita[len(medicamentos)] += 1
        total_medicamentos += len(medicamentos)
        for medicamento in medicamentos:
            if medicamento["duracion_dias"] >= MINIMO_DIAS_Q1:
                grupos_q1[anio, medicamento["farmaco"]] += 1
        candidatos_q2 += visita["estado"] == "cerrada" and inicio_q2 <= fecha < fin_q2

    aptos_q1 = sum(grupos_q1.values())
    return {
        "documentos": len(visitas),
        "pacientes": len(visitas_por_paciente),
        "pacientes_ajustados_en_cortes": ajustes,
        "visitas_por_paciente": dict(
            sorted(Counter(visitas_por_paciente.values()).items())
        ),
        "visitas_por_mes_utc": visitas_por_mes,
        "visitas_por_anio_utc": visitas_por_anio,
        "total_medicamentos": total_medicamentos,
        "medicamentos_por_visita": medicamentos_por_visita,
        "promedio_medicamentos_por_visita": total_medicamentos / len(visitas),
        "q1": {
            "duracion_minima_dias": MINIMO_DIAS_Q1,
            "medicamentos_aptos": aptos_q1,
            "proporcion_medicamentos_aptos": aptos_q1 / total_medicamentos
            if total_medicamentos
            else 0,
            "total_grupos": len(grupos_q1),
            "grupos": [
                {"anio": int(anio), "farmaco": farmaco, "medicamentos": cantidad}
                for (anio, farmaco), cantidad in sorted(grupos_q1.items())
            ],
        },
        "q2": {
            "inicio_utc_incluido": inicio_q2,
            "fin_utc_excluido": fin_q2,
            "estado": "cerrada",
            "visitas_candidatas": candidatos_q2,
            "proporcion_visitas_candidatas": candidatos_q2 / len(visitas),
        },
    }


def exportar(salida, tamano, visitas, ajustes, semilla):
    """Publica el archivo y su manifiesto juntos al terminar la escritura."""
    destino = salida / f"visitas-{tamano}"
    with TemporaryDirectory(dir=salida, prefix=".generador-") as temporal:
        preparado = Path(temporal) / destino.name
        preparado.mkdir()
        ndjson = preparado / "visitas.ndjson"
        huella = hashlib.sha256()
        total_bytes = 0
        with ndjson.open("wb") as archivo:
            for visita in visitas:
                linea = (
                    json.dumps(visita, ensure_ascii=False, separators=(",", ":")) + "\n"
                ).encode()
                archivo.write(linea)
                huella.update(linea)
                total_bytes += len(linea)

        manifiesto = {
            "version_generador": VERSION,
            "python": platform.python_version(),
            "dataset_id": destino.name,
            "semilla": semilla,
            "periodo_utc": {
                "inicio_incluido": iso_utc(INICIO),
                "fin_excluido": iso_utc(FIN),
            },
            "archivo": ndjson.name,
            "bytes_ndjson": total_bytes,
            "sha256": huella.hexdigest(),
            **resumen(visitas, ajustes),
        }
        (preparado / "manifiesto.json").write_text(
            json.dumps(manifiesto, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        try:
            preparado.rename(destino)
        except OSError:
            if not destino.is_dir():
                raise
            if not all(
                (destino / archivo.name).is_file()
                and cmp(archivo, destino / archivo.name, shallow=False)
                for archivo in preparado.iterdir()
            ):
                raise FileExistsError(
                    f"{destino} contiene resultados distintos. Usa otra salida."
                ) from None
    return destino, manifiesto["sha256"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, default=SEMILLA)
    parser.add_argument(
        "--tamano", choices=TAMANOS, type=int, action="append", help="Se puede repetir."
    )
    parser.add_argument(
        "--salida", type=Path, default=Path(__file__).resolve().parent / "data"
    )
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    for tamano, visitas, ajustes in generar_tamanos(
        args.semilla, args.tamano or TAMANOS
    ):
        try:
            ruta, huella = exportar(args.salida, tamano, visitas, ajustes, args.semilla)
        except FileExistsError as error:
            parser.exit(1, f"{error}\n")
        print(f"{ruta}: {huella}")


if __name__ == "__main__":
    main()
