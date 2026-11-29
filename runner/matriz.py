"""Ejecuta y reanuda una campaña de una consulta y un dataset."""

import argparse
import csv
import fcntl
import json
import math
import os
import signal
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

import yaml

from runner.concurrencia import Interrupcion, correr
from runner.minimo import CONFIG_PREDETERMINADA, CSV_COLUMNAS
from workloads.conexion import MOTORES
from workloads.verificar import CONSULTAS

PAUSA_REVISION = 3


@contextmanager
def escribir_atomico(ruta):
    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="",
        dir=ruta.parent,
        prefix=".escritura-",
        delete=False,
    ) as archivo:
        temporal = Path(archivo.name)
        try:
            yield archivo
            archivo.flush()
            os.fsync(archivo.fileno())
            archivo.close()
            temporal.replace(ruta)
        finally:
            temporal.unlink(missing_ok=True)


def guardar(ruta, contenido):
    with escribir_atomico(ruta) as archivo:
        json.dump(contenido, archivo, indent=2, ensure_ascii=False)
        archivo.write("\n")


def leer(ruta):
    return json.loads(ruta.read_bytes())


def ahora():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def fila_csv(meta):
    inicial = meta.get("estado_inicial", {})
    final = meta.get("estado_final", {})
    dispositivo, carga = meta["config"]["dispositivo"], meta["carga"]
    completo = meta["status"] == "completed"
    muestra = meta.get("ultima_muestra")
    mismo_arranque = bool(final and inicial and final["boot_id"] == inicial["boot_id"])
    oom = ""
    if inicial and muestra and int(muestra["oom_kill"]) > inicial["oom_kill"]:
        oom = 1
    elif mismo_arranque:
        oom = int(final["oom_kill"] > inicial["oom_kill"])

    return {
        "run_id": meta["run_id"],
        "timestamp_start": meta.get("timestamp_start", meta["creado"]),
        "device_id": dispositivo["id"],
        "thermal_condition": dispositivo["condicion_termica"],
        "os_version": inicial.get("os_version", ""),
        "kernel_version": inicial.get("kernel_version", ""),
        "engine": carga["motor"],
        "engine_version": meta.get("engine_version", ""),
        "dataset_id": carga["dataset_id"],
        "dataset_hash": carga["dataset_sha256"],
        "document_count": carga["documentos"],
        "query_id": meta["consulta"],
        "concurrency": meta["concurrencia"],
        "run_number": meta["repeticion"],
        **meta.get("metricas", {}),
        "error_count": 0 if completo else 1,
        "oom_killed": oom,
        "rebooted": int(not mismo_arranque) if final and inicial else "",
        "result_validation": "ok" if completo else "",
        "status": meta["status"],
    }


def reconstruir_csv(salida, intentos):
    with escribir_atomico(salida / "matriz.csv") as archivo:
        escritor = csv.DictWriter(archivo, CSV_COLUMNAS, lineterminator="\n")
        escritor.writeheader()
        ordenados = sorted(intentos, key=lambda meta: (meta["creado"], meta["run_id"]))
        escritor.writerows(fila_csv(meta) for meta in ordenados)


def recuperar(salida):
    intentos = []
    for ruta in sorted(salida.glob("*/meta.json")):
        meta = leer(ruta)
        if meta["run_id"] != ruta.parent.name:
            raise ValueError(
                f"El identificador del intento difiere de su directorio: {ruta.parent.name}"
            )
        if meta["status"] == "running":
            meta.update(
                status="interrupted",
                causa="El coordinador anterior terminó sin cerrar el intento.",
            )
            guardar(ruta, meta)
        intentos.append(meta)
    return intentos


def intentar(salida, campana, cantidad, repeticion):
    creado = ahora()
    identificador = (
        creado[:19].replace(":", "").replace("-", "") + "Z-" + uuid4().hex[:8]
    )
    carpeta = salida / identificador
    carpeta.mkdir()
    ruta = carpeta / "meta.json"
    meta = dict(
        campana,
        run_id=identificador,
        creado=creado,
        concurrencia=cantidad,
        repeticion=repeticion,
        status="running",
        uso=campana["config"].get("uso", "prueba_instrumental_5.2"),
    )
    guardar(ruta, meta)
    try:
        meta["metricas"] = correr(
            campana["carga"],
            campana["consulta"],
            campana["config"],
            cantidad,
            campana["referencia"],
            carpeta,
            meta,
        )
        meta["status"] = "completed"
    except (Interrupcion, subprocess.SubprocessError, KeyboardInterrupt) as error:
        meta.update(status="interrupted", causa=str(error) or type(error).__name__)
    except Exception as error:  # noqa: BLE001 - conservar los intentos fallidos y su causa
        meta.update(status="failed", causa=f"{type(error).__name__}: {error}")
    guardar(ruta, meta)
    print(identificador, meta["status"], meta.get("causa", ""), flush=True)
    return meta


def ejecutar(salida, campana, *, revisada=None):
    salida.mkdir(parents=True, exist_ok=True)
    with (salida / ".coordinador.lock").open("a") as bloqueo:
        fcntl.flock(bloqueo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        registro = salida / "campana.json"
        if registro.exists():
            if leer(registro) != campana:
                raise ValueError(
                    "El directorio pertenece a una campaña con parámetros distintos."
                )
        else:
            guardar(registro, campana)
        intentos = recuperar(salida)
        reconstruir_csv(salida, intentos)
        completados = {
            (meta["concurrencia"], meta["repeticion"]): meta["run_id"]
            for meta in intentos
            if meta["status"] == "completed"
        }
        fases = campana["config"]["corrida"]
        revisar_primera = fases.get("revisar_primera", False)
        if revisada is not None:
            primeras = {
                completados.get((cantidad, 1)) for cantidad in fases["concurrencias"]
            }
            if not revisar_primera or revisada not in primeras:
                raise ValueError(
                    "La revisión debe identificar una primera repetición completada "
                    "de esta campaña."
                )
            marca = salida / revisada / "revision.json"
            if not marca.exists():
                guardar(marca, {"run_id": revisada, "registrada": ahora()})
        for cantidad in fases["concurrencias"]:
            for repeticion in range(1, fases["repeticiones"] + 1):
                run_id = completados.get((cantidad, repeticion))
                if run_id is None:
                    meta = intentar(salida, campana, cantidad, repeticion)
                    intentos.append(meta)
                    reconstruir_csv(salida, intentos)
                    if meta["status"] != "completed":
                        return 1
                    run_id = meta["run_id"]
                if revisar_primera and repeticion == 1:
                    marca = salida / run_id / "revision.json"
                    if not marca.exists():
                        print(
                            f"Primera repetición pendiente de revisión: {salida / run_id}"
                        )
                        return PAUSA_REVISION
                    if leer(marca)["run_id"] != run_id:
                        raise ValueError(
                            f"La revisión no corresponde al intento {run_id}."
                        )
        return 0


def cargar_campana(args, parser):
    config = yaml.safe_load(args.config.read_bytes())
    recibo = leer(args.carga)
    comparacion = leer(args.referencia)
    return preparar_campana(config, recibo, comparacion, args.consulta, parser)


def preparar_campana(config, recibo, comparacion, consulta, parser):
    carga = {
        campo: recibo[campo]
        for campo in ("motor", "base", "dataset_id", "dataset_sha256", "documentos")
    }
    if (
        carga["motor"] not in MOTORES
        or carga["dataset_sha256"] != comparacion["dataset_sha256"]
    ):
        parser.error("El motor o la huella de la carga difiere de la referencia.")
    fases = config["corrida"]
    tiempos = (
        "warmup_s",
        "medicion_s",
        "cooldown_s",
        "timeout_consulta_s",
        "silencio_telemetria_s",
    )
    if any(
        not isinstance(fases[campo], (int, float)) or not 0 < fases[campo] < math.inf
        for campo in tiempos
    ):
        parser.error("Los tiempos de las fases deben ser positivos y finitos.")
    if fases["medicion_s"] < 3 or fases["silencio_telemetria_s"] < 2:
        parser.error(
            "La medición requiere al menos 3 s y la telemetría tiene un periodo de 1 s."
        )
    if fases["concurrencias"] not in ([1], [1, 2], [1, 2, 5]):
        parser.error("Las concurrencias deben avanzar de 1 a 2 y después a 5.")
    if type(fases["repeticiones"]) is not int or fases["repeticiones"] < 1:
        parser.error("El número de repeticiones debe ser entero y positivo.")
    if not 0 < fases["temperatura_parada_c"] < math.inf:
        parser.error("Se necesita un umbral de temperatura válido.")
    banda = fases.get("inicio_termico")
    if banda is not None and (
        not 0 < banda["max_c"] < fases["temperatura_parada_c"]
        or type(banda["muestras"]) is not int
        or banda["muestras"] < 1
        or not banda["muestras"] <= banda["max_espera_s"] < math.inf
    ):
        parser.error("La banda de inicio térmico es inválida.")
    return {
        "config": config,
        "carga": carga,
        "consulta": consulta,
        "referencia": comparacion["coincidencias"][consulta],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_PREDETERMINADA)
    parser.add_argument("--carga", type=Path, required=True)
    parser.add_argument("--referencia", type=Path, required=True)
    parser.add_argument("--consulta", choices=CONSULTAS, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    try:
        return ejecutar(args.salida, cargar_campana(args, parser))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"{error}\n")


def interrumpir_coordinador(_senal, _frame):
    raise KeyboardInterrupt("El coordinador recibió SIGTERM.")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrumpir_coordinador)
    raise SystemExit(main())
