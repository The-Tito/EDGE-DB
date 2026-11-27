"""Ejecuta una corrida instrumental de un cliente desde la Mac."""

import argparse
import csv
import json
import math
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import yaml

from runner import telemetria
from workloads.conexion import MOTORES, WORKLOADS, conectar, leer_sql
from workloads.verificar import (
    CONSULTAS,
    PERMITIR_DISCO_MONGO,
    canonizar,
    verificar_origen_mongo,
    verificar_origen_postgres,
)

CSV_COLUMNAS = [
    "run_id",
    "timestamp_start",
    "device_id",
    "thermal_condition",
    "os_version",
    "kernel_version",
    "engine",
    "engine_version",
    "dataset_id",
    "dataset_hash",
    "document_count",
    "query_id",
    "concurrency",
    "run_number",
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
    "throttling_flags",
    "power_w_mean",
    "energy_wh",
    "energy_j_per_1000_docs",
    "error_count",
    "oom_killed",
    "rebooted",
    "result_validation",
    "status",
]
CONFIG_PREDETERMINADA = Path(__file__).with_name("config.yaml")
RAIZ = Path(__file__).resolve().parents[1]


@contextmanager
def preparar_consulta(carga, consulta, timeout):
    motor = carga["motor"]
    huella, documentos = carga["dataset_sha256"], carga["documentos"]
    with conectar(motor, carga["base"]) as conexion:
        if motor == "mongo":
            from bson import json_util
            from pymongo import timeout as limite

            with limite(timeout):
                coleccion = verificar_origen_mongo(conexion, huella, documentos)
                version = conexion.command("buildInfo")["version"]
            pipeline = json_util.loads(
                (WORKLOADS / "mongo" / f"{consulta}.json").read_bytes()
            )

            def ejecutar():
                with limite(timeout):
                    return list(
                        coleccion.aggregate(pipeline, allowDiskUse=PERMITIR_DISCO_MONGO)
                    )

            yield version, ejecutar
        else:
            conexion.autocommit = True
            sentencia = leer_sql(f"{consulta}.sql")
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT set_config('statement_timeout', %s, false)",
                    (f"{timeout}s",),
                )
                verificar_origen_postgres(cursor, huella, documentos)
                version = cursor.execute("SHOW server_version").fetchone()[
                    "server_version"
                ]

                def ejecutar():
                    return cursor.execute(sentencia).fetchall()

                yield version, ejecutar


def medir(consulta, ejecutar, configuracion, referencia, carpeta, meta):
    warmup_hasta = time.monotonic_ns() + int(configuracion["warmup_s"] * 1e9)
    filas_referencia = ejecutar()
    canon = canonizar(consulta, filas_referencia, None)
    if any(canon[campo] != referencia[campo] for campo in ("filas", "sha256")):
        raise ValueError("La consulta de warm-up difiere de la referencia de 4.5.")
    while time.monotonic_ns() < warmup_hasta:
        ejecutar()

    latencias = []
    with (carpeta / "latencias.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(("consulta_n", "latencia_ns"))
        comienzo_civil = datetime.now(UTC).isoformat(timespec="milliseconds")
        inicio = time.monotonic_ns()
        objetivo = inicio + int(configuracion["medicion_s"] * 1e9)
        while (comienzo := time.monotonic_ns()) < objetivo:
            filas = ejecutar()
            latencia = time.monotonic_ns() - comienzo
            if filas != filas_referencia:
                raise ValueError("Una respuesta medida difiere del warm-up validado.")
            latencias.append(latencia)
            escritor.writerow((len(latencias), latencia))
        fin = time.monotonic_ns()
    if not latencias:
        raise ValueError("La ventana terminó sin respuestas.")
    meta.update(
        timestamp_start=comienzo_civil,
        inicio_monotonic_mac_ns=inicio,
        fin_monotonic_mac_ns=fin,
        consultas_completas=len(latencias),
        duracion_medida_s=(fin - inicio) / 1e9,
        resultado={"filas": canon["filas"], "sha256": canon["sha256"]},
    )
    time.sleep(configuracion["cooldown_s"])
    return latencias


def medir_rendimiento(latencias, duracion):
    orden = sorted(latencias)
    campos = {"throughput_qps": len(orden) / duracion}
    for p in (50, 95, 99):
        rango = math.ceil(len(orden) * p / 100)
        campos[f"latency_p{p}_ms"] = orden[rango - 1] / 1e6
    return campos


def ejecutar_corrida(args, config, carga, referencia, carpeta, meta):
    dispositivo = config["dispositivo"]
    fases = config["corrida"]
    host = dispositivo["host_ssh"]
    anterior = telemetria.estado(host)
    meta["estado_inicial"] = anterior
    if (
        anterior["hostname"] != dispositivo["id"]
        or anterior["arquitectura"] != "aarch64"
    ):
        raise ValueError("El dispositivo no coincide con la Raspberry A configurada.")
    if int(anterior["throttled"], 16) & 0xF:
        raise ValueError(
            "La Pi tiene un aviso activo de voltaje, frecuencia o temperatura."
        )
    meta["red_reloj"] = telemetria.reloj(host, carpeta / "reloj.csv")
    with preparar_consulta(carga, args.consulta, fases["timeout_consulta_s"]) as (
        version,
        ejecutar,
    ):
        ancla = telemetria.ancla_uptime(host)
        meta["ancla_inicial"] = ancla
        # Dos consultas pueden extender warm-up y medición más allá de su plazo.
        segundos = (
            fases["warmup_s"]
            + fases["medicion_s"]
            + fases["cooldown_s"]
            + 2 * fases["timeout_consulta_s"]
            + 6
        )
        with telemetria.muestrear(host, segundos, carga["motor"], carpeta):
            time.sleep(2)
            latencias = medir(args.consulta, ejecutar, fases, referencia, carpeta, meta)
    meta["ancla_final"] = telemetria.ancla_uptime(host)
    posterior = telemetria.estado(host)
    meta["estado_final"] = posterior
    if (
        posterior["boot_id"] != anterior["boot_id"]
        or posterior["oom_kill"] != anterior["oom_kill"]
    ):
        raise ValueError("Cambió el arranque o el contador OOM de la Pi.")
    resumen, intervalo = telemetria.resumir(
        carpeta / "telemetria.csv",
        (ancla, meta["ancla_final"]),
        meta["inicio_monotonic_mac_ns"] / 1e9,
        meta["fin_monotonic_mac_ns"] / 1e9,
    )
    meta["intervalo_telemetria"] = intervalo
    fila = {
        "run_id": carpeta.name,
        "timestamp_start": meta["timestamp_start"],
        "device_id": dispositivo["id"],
        "thermal_condition": dispositivo["condicion_termica"],
        "os_version": anterior["os_version"],
        "kernel_version": anterior["kernel_version"],
        "engine": carga["motor"],
        "engine_version": version,
        "dataset_id": carga["dataset_id"],
        "dataset_hash": carga["dataset_sha256"],
        "document_count": carga["documentos"],
        "query_id": args.consulta,
        "concurrency": 1,
        "run_number": args.repeticion,
        **medir_rendimiento(latencias, meta["duracion_medida_s"]),
        **resumen,
        "power_w_mean": "",
        "energy_wh": "",
        "energy_j_per_1000_docs": "",
        "error_count": 0,
        "oom_killed": 0,
        "rebooted": 0,
        "result_validation": "ok",
        "status": "completed",
    }
    return fila


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_PREDETERMINADA)
    parser.add_argument("--carga", type=Path, required=True)
    parser.add_argument("--referencia", type=Path, required=True)
    parser.add_argument("--consulta", choices=CONSULTAS, required=True)
    parser.add_argument("--salida", type=Path, default=RAIZ / "results" / "raw")
    parser.add_argument("--repeticion", type=int, default=1)
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_bytes())
    carga = json.loads(args.carga.read_bytes())
    comparacion = json.loads(args.referencia.read_bytes())
    if (
        carga["motor"] not in MOTORES
        or carga["dataset_sha256"] != comparacion["dataset_sha256"]
    ):
        parser.error(
            "El motor o la huella del registro de carga difiere de la referencia."
        )
    fases = config["corrida"]
    if args.repeticion < 1 or any(
        not 0 < fases[campo] < math.inf
        for campo in ("warmup_s", "medicion_s", "cooldown_s", "timeout_consulta_s")
    ):
        parser.error("Los tiempos y el número de repetición deben ser positivos.")
    identificador = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    carpeta = args.salida / identificador
    carpeta.mkdir(parents=True)
    meta = {
        "run_id": identificador,
        "uso": "prueba_instrumental_5.1",
        "config": config,
        "carga": carga,
        "consulta": args.consulta,
        "referencia": comparacion["coincidencias"][args.consulta],
    }
    try:
        fila = ejecutar_corrida(args, config, carga, meta["referencia"], carpeta, meta)
        with (carpeta / "corrida.csv").open(
            "w", newline="", encoding="utf-8"
        ) as archivo:
            escritor = csv.DictWriter(archivo, CSV_COLUMNAS, lineterminator="\n")
            escritor.writeheader()
            escritor.writerow(fila)
        meta["status"] = "completed"
    except Exception as error:
        meta.update(status="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        (carpeta / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(carpeta)


if __name__ == "__main__":
    main()
