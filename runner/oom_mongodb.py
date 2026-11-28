"""Mide una agregación bloqueante de MongoDB en la Raspberry A."""

import argparse
import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier, Event

from pymongo import MongoClient, timeout
from pymongo.errors import OperationFailure, PyMongoError

HOST = "edge-a-usb"
BASE = "edge_visitas_400000"
MARCA = "edge-oom-group"
MUESTRA = """
set -e
while :; do
  pid=$(pidof mongod || true)
  rss=0
  if [ -n "$pid" ] && [ -r "/proc/$pid/status" ]; then
    rss=$(awk '/^VmRSS:/ {print $2}' "/proc/$pid/status" 2>/dev/null || true)
  fi
  echo "$(date +%s) ${pid:-0} ${rss:-0} $(awk '/^MemAvailable:/ {print $2}' /proc/meminfo) $(awk '/^oom_kill / {print $2}' /proc/vmstat) $(cat /sys/class/thermal/thermal_zone0/temp) $(sudo -n vcgencmd get_throttled)"
  sleep 1
done
"""


def pipeline(n):
    return [
        {"$match": {"_id": {"$lte": n}}},
        {
            "$group": {
                "_id": {
                    "paciente": "$paciente_id",
                    "dia": {"$dateTrunc": {"date": "$fecha", "unit": "day"}},
                },
                "visitas": {"$sum": 1},
                "primera": {"$first": "$$ROOT"},
            }
        },
        {
            "$group": {
                "_id": None,
                "grupos": {"$sum": 1},
                "visitas": {"$sum": "$visitas"},
                "bytes_muestra": {"$sum": {"$bsonSize": "$primera"}},
            }
        },
    ]


def consulta(coleccion, n, grupos):
    with timeout(75):
        (recibida,) = coleccion.aggregate(
            pipeline(n), allowDiskUse=False, maxTimeMS=55000, comment=MARCA
        )
    if recibida["visitas"] != n or recibida["grupos"] != grupos:
        raise ValueError(f"Respuesta incorrecta: {recibida}")
    return recibida


def oraculo():
    ruta = Path("dataset/data/visitas-400000/visitas.ndjson")
    grupos = set()
    acumulados = {}
    with ruta.open() as entrada:
        documentos = {}
        for linea in entrada:
            doc = json.loads(linea)
            fecha = doc["fecha"]
            if isinstance(fecha, dict):
                fecha = fecha["$date"]
            documentos[doc["_id"]] = (doc["paciente_id"], fecha[:10])
    if len(documentos) != 400000:
        raise ValueError("El corpus local no contiene 400 000 IDs distintos.")
    for i in range(1, 400001):
        grupos.add(documentos[i])
        if i % 25000 == 0:
            acumulados[i] = len(grupos)
    return acumulados


def guardar(archivo, evento):
    archivo.write(json.dumps(evento, ensure_ascii=False) + "\n")
    archivo.flush()


def ronda(cliente, n, grupos, cantidad, archivo, ruta, pid, oom):
    barrera = Barrier(cantidad + 1)
    parar = Event()
    c = cliente[BASE].visitas
    limite = time.monotonic() + 60

    def cargar():
        respuestas = 0
        barrera.wait(timeout=10)
        try:
            while not parar.is_set() and time.monotonic() < limite:
                consulta(c, n, grupos)
                respuestas += 1
        except (PyMongoError, ValueError) as error:
            parar.set()
            return {
                "respuestas": respuestas,
                "error": str(error),
                "codigo": getattr(error, "code", None),
            }
        return {"respuestas": respuestas}

    inicio = time.time()
    guardar(archivo, {"fase": "inicio", "clientes": cantidad, "epoch": inicio})
    with ThreadPoolExecutor(max_workers=cantidad) as pool:
        tareas = [pool.submit(cargar) for _ in range(cantidad)]
        barrera.wait(timeout=10)
        max_activas = 0
        seguridad = None
        while not all(t.done() for t in tareas):
            if time.time() - ruta.stat().st_mtime > 6:
                parar.set()
                seguridad = seguridad or "silencio de telemetría"
            actual, contador, temp, flags = estado(ruta)
            if actual != pid or contador != oom:
                parar.set()
                seguridad = "cambió el PID o el contador OOM"
            elif seguridad is None and (temp >= 70000 or flags != "throttled=0x0"):
                parar.set()
                seguridad = "límite térmico o de firmware"
                subprocess.run(
                    [
                        "ssh",
                        "-o",
                        "BatchMode=yes",
                        "-o",
                        "ConnectTimeout=5",
                        HOST,
                        "sudo -n systemctl stop edge-mongo-cap",
                    ],
                    check=False,
                    timeout=20,
                )
            try:
                with timeout(1.5):
                    ops = list(
                        cliente.admin.aggregate(
                            [
                                {
                                    "$currentOp": {
                                        "allUsers": True,
                                        "idleConnections": False,
                                    }
                                },
                                {
                                    "$match": {
                                        "active": True,
                                        "command.comment": MARCA,
                                        "command.aggregate": "visitas",
                                    }
                                },
                                {"$count": "activas"},
                            ]
                        )
                    )
                max_activas = max(max_activas, ops[0]["activas"] if ops else 0)
            except PyMongoError:
                pass
            time.sleep(0.75)
        resultados = [t.result() for t in tareas]
    completo = seguridad is None and all(
        r["respuestas"] and "error" not in r for r in resultados
    )
    registrar = {
        "fase": "fin",
        "clientes": cantidad,
        "epoch": time.time(),
        "completo": completo,
        "activas_max": max_activas,
        "seguridad": seguridad,
        "resultados": resultados,
    }
    guardar(archivo, registrar)
    print(
        f"Clientes {cantidad}, completas {completo}, máximo activo {max_activas}",
        flush=True,
    )
    return completo


def estado(ruta):
    with ruta.open() as entrada:
        campos = entrada.readlines()[-1].split()
    return int(campos[1]), int(campos[4]), int(campos[5]), campos[6]


def experimentar(destino, visitas):
    acumulados = oraculo()
    with (
        MongoClient(
            os.environ["EDGE_MONGO_URI"], serverSelectionTimeoutMS=2500
        ) as cliente,
        (destino / "intentos.jsonl").open("w") as eventos,
        (destino / "telemetria.txt").open("w") as datos,
        (destino / "telemetria.stderr.txt").open("w") as stderr,
    ):
        proceso = subprocess.Popen(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", HOST, MUESTRA],
            stdout=datos,
            stderr=stderr,
        )
        ruta = destino / "telemetria.txt"
        try:
            time.sleep(2)
            pid, oom, _, flags = estado(ruta)
            if not pid or flags != "throttled=0x0":
                raise RuntimeError("El estado inicial no permite empezar.")
            elegido = None
            for n in visitas:
                inicio = time.time()
                try:
                    respuesta = consulta(cliente[BASE].visitas, n, acumulados[n])
                except OperationFailure as error:
                    guardar(
                        eventos,
                        {
                            "fase": "calibracion",
                            "visitas": n,
                            "codigo": error.code,
                            "error": str(error),
                        },
                    )
                    if error.code != 292:
                        raise
                    break
                guardar(
                    eventos,
                    {
                        "fase": "calibracion",
                        "visitas": n,
                        "inicio": inicio,
                        "fin": time.time(),
                        "respuesta": respuesta,
                    },
                )
                elegido = n
            if elegido is None:
                raise RuntimeError("La calibración no produjo una consulta válida.")
            (destino / "consulta.json").write_text(
                json.dumps(pipeline(elegido), indent=2) + "\n"
            )
            guardar(
                eventos,
                {
                    "fase": "config",
                    "visitas": elegido,
                    "allowDiskUse": False,
                    "pid": pid,
                    "oom_inicial": oom,
                    "ventana_s": 60,
                },
            )
            print(f"Calibración fijada en {elegido} visitas", flush=True)
            for cantidad in range(1, 17):
                consecutivas = 0
                inicio_espera = time.monotonic()
                while consecutivas < 3:
                    actual, contador, temp, flags = estado(ruta)
                    if (
                        actual != pid
                        or contador != oom
                        or temp >= 70000
                        or flags != "throttled=0x0"
                    ):
                        raise RuntimeError("Cambió el estado de seguridad de la Pi.")
                    if time.monotonic() - inicio_espera > 90:
                        raise RuntimeError("No se alcanzó la banda térmica inicial.")
                    consecutivas = consecutivas + 1 if temp <= 46000 else 0
                    time.sleep(1.1)
                if not ronda(
                    cliente,
                    elegido,
                    acumulados[elegido],
                    cantidad,
                    eventos,
                    ruta,
                    pid,
                    oom,
                ):
                    break
        finally:
            proceso.terminate()
            proceso.wait(timeout=5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--visitas", type=int, choices=range(25000, 400001, 25000))
    args = parser.parse_args()
    prefijos = (
        (args.visitas,)
        if args.visitas
        else (50000, 100000, 175000, 250000, 325000, 400000)
    )
    experimentar(args.salida, prefijos)
