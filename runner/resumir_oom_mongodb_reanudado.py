"""Genera la tabla de concurrencia desde el intento reanudado de MongoDB."""

import csv
import json
from pathlib import Path
from statistics import median

BASE = Path("results/raw/oom-mongodb/edge-a-20261128-reanudado")


def main():
    with (BASE / "mongo-red-presion.csv").open() as archivo:
        desfase = median(
            (
                (int(f["envio_mac_ns"]) + int(f["recepcion_mac_ns"])) / 2
                - int(f["pi_ns"])
            )
            / 1e9
            for f in csv.DictReader(archivo)
        )
    muestras = [s.split() for s in (BASE / "telemetria.txt").read_text().splitlines()]
    eventos = [
        json.loads(s) for s in (BASE / "intentos.jsonl").read_text().splitlines()
    ]
    previos = {}
    print(
        "| Clientes | Agregaciones activas observadas | Respuestas válidas | RAM disponible mínima (MiB) | Resultado |"
    )
    print("|---:|---:|---:|---:|---|")
    for fila in eventos:
        if fila["fase"] == "inicio":
            previos[fila["clientes"]] = fila["epoch"]
        if fila["fase"] != "fin":
            continue
        clientes = fila["clientes"]
        ventana = [
            int(m[3]) / 1024
            for m in muestras
            if previos[clientes] <= int(m[0]) + desfase <= fila["epoch"]
        ]
        respuestas = sum(r["respuestas"] for r in fila["resultados"])
        ram = f"{min(ventana):.2f}" if ventana else "—"
        estado = "Completada" if fila["completo"] else "Interrumpida"
        print(
            f"| {clientes} | {fila['activas_max']} | {respuestas} | {ram} | {estado} |"
        )


if __name__ == "__main__":
    main()
