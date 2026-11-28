"""Acota el OOM de MongoDB graduando volumen y concurrencia."""

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

from pymongo import MongoClient

from runner.oom_mongodb import HOST, MUESTRA, estado, guardar, pipeline, ronda

PREFIJOS = (50000, 60000, 70000, 80000, 90000, 100000)
SSH = [
    "ssh",
    "-o",
    "BatchMode=yes",
    "-o",
    "ConnectTimeout=5",
    "-o",
    "ServerAliveInterval=3",
    "-o",
    "ServerAliveCountMax=2",
    HOST,
]


def oraculo():
    ruta = Path("dataset/data/visitas-400000/visitas.ndjson")
    with ruta.open() as archivo:
        datos = [json.loads(linea) for linea in archivo]
    datos.sort(key=lambda d: d["_id"])
    if len(datos) != 400000 or any(doc["_id"] != i for i, doc in enumerate(datos, 1)):
        raise ValueError("El corpus no coincide con los identificadores esperados.")
    grupos = set()
    esperados = {}
    for doc in datos[: PREFIJOS[-1]]:
        fecha = doc["fecha"]
        if isinstance(fecha, dict):
            fecha = fecha["$date"]
        grupos.add((doc["paciente_id"], fecha[:10]))
        if doc["_id"] in PREFIJOS:
            esperados[doc["_id"]] = len(grupos)
    return esperados


def enfriar(ruta, pid, oom):
    hasta = time.monotonic() + 90
    seguidas = 0
    while time.monotonic() < hasta:
        if time.time() - ruta.stat().st_mtime > 6:
            raise RuntimeError("Silencio de telemetría antes del escalón.")
        actual, contador, temperatura, flags = estado(ruta)
        if (
            (actual, contador) != (pid, oom)
            or flags != "throttled=0x0"
            or temperatura >= 70000
        ):
            raise RuntimeError("Cambió el estado de seguridad de la Pi.")
        seguidas = seguidas + 1 if temperatura <= 46000 else 0
        if seguidas == 3:
            return
        time.sleep(1.1)
    raise RuntimeError("No se alcanzó la banda térmica de inicio.")


def remoto(orden):
    subprocess.run([*SSH, orden], check=True, timeout=12)


def buscar(destino):
    esperados = oraculo()
    etapas = [(50000, 1), *((n, 2) for n in PREFIJOS)]
    etapas.extend((PREFIJOS[-1], clientes) for clientes in range(3, 6))
    ruta = destino / "telemetria.txt"
    with (
        MongoClient(
            os.environ["EDGE_MONGO_URI"], serverSelectionTimeoutMS=2500
        ) as cliente,
        ruta.open("w") as datos,
        (destino / "telemetria.stderr.txt").open("w") as errores,
        (destino / "escalones.jsonl").open("w") as indice,
    ):
        proceso = subprocess.Popen([*SSH, MUESTRA], stdout=datos, stderr=errores)
        try:
            time.sleep(2.5)
            pid, oom, _, flags = estado(ruta)
            if not pid or flags != "throttled=0x0":
                raise RuntimeError("El estado inicial impide comenzar.")
            for visitas, clientes in etapas:
                enfriar(ruta, pid, oom)
                carpeta = destino / f"v{visitas}-c{clientes}"
                carpeta.mkdir()
                (carpeta / "consulta.json").write_text(
                    json.dumps(pipeline(visitas), indent=2) + "\n"
                )
                unidad = f"edge-mver-v{visitas}-c{clientes}"
                remoto(
                    f"sudo -n systemd-run --unit={unidad} --on-active=145s "
                    "-p OOMScoreAdjust=-900 /usr/bin/systemctl stop edge-mongo-cap.service "
                    f"&& sudo -n sh -c 'echo \"<3>EDGE-MVER v{visitas} c{clientes}\" >/dev/kmsg'"
                )
                guardar(
                    indice,
                    {
                        "visitas": visitas,
                        "clientes": clientes,
                        "pid": pid,
                        "oom_inicial": oom,
                    },
                )
                print(f"{visitas} visitas, {clientes} clientes", flush=True)
                with (carpeta / "intentos.jsonl").open("w") as intentos:
                    completo = ronda(
                        cliente,
                        visitas,
                        esperados[visitas],
                        clientes,
                        intentos,
                        ruta,
                        pid,
                        oom,
                    )
                if not completo:
                    return
                remoto(f"sudo -n systemctl stop {unidad}.timer")
        finally:
            proceso.terminate()
            proceso.wait(timeout=7)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    buscar(parser.parse_args().destino)
