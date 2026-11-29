"""Consolida las repeticiones de una campaña física de Raspberry A."""

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median, quantiles

import yaml

from runner.final import CONFIG
from runner.minimo import CSV_COLUMNAS

METRICAS = (
    "throughput_qps",
    "latency_p50_ms",
    "latency_p95_ms",
    "latency_p99_ms",
    "cpu_percent_mean",
    "cpu_percent_max",
    "rss_max_mb",
    "available_memory_min_mb",
    "io_read_bytes",
    "io_write_bytes",
    "temperature_max_c",
    "cpu_frequency_mean_mhz",
)


def resumir(valores):
    mediana = median(valores) if valores else None
    rango = None
    if len(valores) >= 2:
        primero, _, tercero = quantiles(valores, n=4, method="inclusive")
        rango = tercero - primero
    return {"mediana": mediana, "iqr": rango}


def leer_celda(carpeta, plan, motor, visitas, consulta):
    ruta = carpeta / "matriz.csv"
    if not ruta.exists():
        return []
    with ruta.open(newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        if lector.fieldnames != CSV_COLUMNAS:
            raise ValueError(f"Cabecera incompatible en {ruta}.")
        filas = list(lector)
    for fila in filas:
        meta = json.loads((carpeta / fila["run_id"] / "meta.json").read_bytes())
        if (
            fila["engine"] != motor
            or int(fila["document_count"]) != visitas
            or fila["query_id"] != consulta
            or fila["device_id"] != plan["dispositivo"]["id"]
            or meta["uso"] != plan["uso"]
            or meta["run_id"] != fila["run_id"]
            or meta["status"] != fila["status"]
            or int(fila["concurrency"]) not in plan["tamanos"][visitas]["concurrencias"]
            or fila["status"] not in {"completed", "interrupted", "failed"}
        ):
            raise ValueError(f"El intento no corresponde a la campaña de {ruta}.")
        fila["respuestas"] = meta.get("consultas_completas")
        fila["causa"] = meta.get("causa")
    return filas


def consolidar(campana, plan):
    celdas = []
    ids = set()
    for motor, version in plan["versiones"].items():
        for visitas, tamano in plan["tamanos"].items():
            for consulta in tamano["medicion_s"]:
                carpeta = campana / motor / f"visitas-{visitas}" / consulta
                filas = leer_celda(carpeta, plan, motor, visitas, consulta)
                for fila in filas:
                    if fila["run_id"] in ids:
                        raise ValueError(f"Intento duplicado: {fila['run_id']}.")
                    ids.add(fila["run_id"])
                for clientes in tamano["concurrencias"]:
                    intentos = [f for f in filas if int(f["concurrency"]) == clientes]
                    validas = [f for f in intentos if f["status"] == "completed"]
                    repeticiones = {int(f["run_number"]) for f in validas}
                    esperadas = plan["corrida"]["repeticiones"]
                    if len(repeticiones) != len(validas) or not repeticiones <= set(
                        range(1, esperadas + 1)
                    ):
                        raise ValueError(
                            f"Repeticiones inválidas en {carpeta}, C{clientes}."
                        )
                    if any(
                        f["engine_version"] != version
                        or f["result_validation"] != "ok"
                        or f["respuestas"] is None
                        or f["respuestas"] <= 0
                        for f in validas
                    ):
                        raise ValueError(
                            f"Validación incompleta en {carpeta}, C{clientes}."
                        )
                    metricas = {}
                    for nombre in METRICAS:
                        numeros = [float(f[nombre]) for f in validas]
                        if not all(math.isfinite(v) for v in numeros):
                            raise ValueError(
                                f"Métrica no finita en {carpeta}: {nombre}."
                            )
                        metricas[nombre] = resumir(numeros)
                    celdas.append(
                        {
                            "motor": motor,
                            "visitas": visitas,
                            "consulta": consulta,
                            "clientes": clientes,
                            "esperadas": esperadas,
                            "validas": len(validas),
                            "fallidas": sum(f["status"] == "failed" for f in intentos),
                            "interrumpidas": sum(
                                f["status"] == "interrupted" for f in intentos
                            ),
                            "p99_soporte_limitado": sum(
                                f["respuestas"] < 100 for f in validas
                            ),
                            "intentos": [
                                {
                                    k: f[k]
                                    for k in ("run_id", "status", "respuestas", "causa")
                                }
                                for f in intentos
                            ],
                            "metricas": metricas,
                        }
                    )
    return celdas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campana", type=Path)
    parser.add_argument("--parcial", action="store_true")
    args = parser.parse_args()
    try:
        if not args.campana.is_dir():
            raise ValueError(f"No existe el directorio {args.campana}.")
        plan = yaml.safe_load(CONFIG.read_bytes())
        celdas = consolidar(args.campana, plan)
        faltantes = sum(c["esperadas"] - c["validas"] for c in celdas)
        if faltantes and not args.parcial:
            raise ValueError(f"Faltan {faltantes} repeticiones válidas.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({"faltantes": faltantes, "celdas": celdas}, indent=2))


if __name__ == "__main__":
    main()
