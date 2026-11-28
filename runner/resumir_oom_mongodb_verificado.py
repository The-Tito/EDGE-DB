"""Genera el resumen de la búsqueda de OOM y coteja la víctima del kernel."""

import csv
import json
import re
from pathlib import Path

BASE = Path("results/raw/oom-mongodb-verificado/edge-a-20261128")
COLUMNAS = [
    "| Visitas | Clientes | Activas observadas | Respuestas válidas | MemAvailable mínimo observado (MiB) | Resultado |",
    "|---:|---:|---:|---:|---:|---|",
]


def eventos(archivo):
    return [json.loads(linea) for linea in archivo.read_text().splitlines()]


def desfase():
    with (BASE / "montaje" / "mongo-red-presion.csv").open() as archivo:
        fila = min(csv.DictReader(archivo), key=lambda dato: int(dato["ida_vuelta_ns"]))
    inicio, pi, fin = (
        int(fila[campo]) for campo in ("envio_mac_ns", "pi_ns", "recepcion_mac_ns")
    )
    return ((inicio + fin) / 2 - pi) / 1e9


def generar():
    diferencia = desfase()
    muestras = [
        linea.split() for linea in (BASE / "telemetria.txt").read_text().splitlines()
    ]
    consola = (BASE / "netconsole.log").read_text()
    recuperado = BASE / "kernel-recuperado.log"
    if recuperado.exists():
        consola = recuperado.read_text()
    filas = COLUMNAS.copy()
    etapas = eventos(BASE / "escalones.jsonl")
    for etapa in etapas:
        n, c, pid = (etapa[k] for k in ("visitas", "clientes", "pid"))
        intento = BASE / f"v{n}-c{c}" / "intentos.jsonl"
        fases = eventos(intento) if intento.exists() else []
        inicio, fin = (
            next((e for e in fases if e["fase"] == fase), None)
            for fase in ("inicio", "fin")
        )
        marcador = f"EDGE-MVER v{n} c{c}"
        evidencia = consola.partition(marcador)[2].split("EDGE-MVER v", 1)[0]
        oom = re.search(rf"global_oom[^\n]*task=mongod,pid={pid}\b", evidencia)
        victima = re.search(rf"Killed process {pid} \(mongod\)", evidencia)
        memoria = [
            int(m[3]) / 1024
            for m in muestras
            if inicio
            and fin
            and inicio["epoch"] <= float(m[0]) + diferencia <= fin["epoch"]
        ]
        if oom and victima:
            resultado = "Interrumpida, OOM global posterior"
        elif not fin:
            resultado = "Sin resultado final"
        else:
            resultado = "Completa" if fin["completo"] else "Interrumpida"
            if fin.get("seguridad"):
                resultado += f" ({fin['seguridad']})"
        respuestas = sum(r["respuestas"] for r in fin["resultados"]) if fin else "—"
        activas = fin["activas_max"] if fin else "—"
        ram = f"{min(memoria):.2f}" if memoria else "—"
        filas.append(f"| {n} | {c} | {activas} | {respuestas} | {ram} | {resultado} |")
    print("\n".join(filas))


if __name__ == "__main__":
    generar()
