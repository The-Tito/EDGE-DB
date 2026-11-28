"""Genera la tabla comparativa desde los intentos y la telemetría de Raspberry A."""

import csv
import json
import re
from pathlib import Path

BASE = Path("results/raw/oom-comparativo/edge-a-20261128")


def desfase(motor, carpeta):
    archivo = (
        BASE / "mongo-100k" / "mongo-red-presion.csv"
        if motor == "MongoDB"
        else carpeta / "red.csv"
    )
    with archivo.open() as f:
        ancla = min(csv.DictReader(f), key=lambda r: int(r["ida_vuelta_ns"]))
    envio, pi, regreso = (
        int(ancla[k]) for k in ("envio_mac_ns", "pi_ns", "recepcion_mac_ns")
    )
    return ((envio + regreso) / 2 - pi) / 1e9


def condiciones():
    for nombre in (
        "mongo-100k",
        "mongo-50k",
        "postgres",
        "postgres-50k",
        "postgres-presion",
    ):
        carpeta = BASE / nombre
        if not (carpeta / "intentos.jsonl").exists():
            continue
        eventos = [
            json.loads(linea)
            for linea in (carpeta / "intentos.jsonl").read_text().splitlines()
        ]
        motor = "MongoDB" if nombre.startswith("mongo") else "PostgreSQL"
        visitas = next(
            (e["visitas"] for e in eventos if e["fase"] == "config"),
            50000 if nombre.endswith("50k") else 100000,
        )
        yield carpeta, motor, visitas, eventos


def oom_postgres(carpeta):
    if carpeta.name != "postgres-presion":
        return False
    registro = BASE / "postgres-presion-kernel-pi.log"
    return (
        registro.exists()
        and "global_oom" in registro.read_text()
        and re.search(r"Killed process \d+ \(postgres\)", registro.read_text())
        is not None
    )


def generar():
    filas = [
        "| Motor | Visitas | `work_mem` | Clientes | Máximo activo observado | Respuestas | RAM mínima (MiB) | Resultado |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for carpeta, motor, visitas, eventos in condiciones():
        desplazamiento = desfase(
            motor, carpeta if carpeta.name != "postgres-50k" else BASE / "postgres"
        )
        muestras = [
            linea.split()
            for linea in (carpeta / "telemetria.txt").read_text().splitlines()
            if len(linea.split()) == 7
        ]
        observador = carpeta / "activas.log"
        conteos = (
            re.findall(
                r"^(\d+(?:\.\d+)?)\|(\d+)$", observador.read_text(), re.MULTILINE
            )
            if observador.exists()
            else []
        )
        hubo_oom = oom_postgres(carpeta)
        comienzo = None
        for evento in eventos:
            if evento["fase"] == "inicio":
                comienzo = evento.get("inicio", evento.get("epoch"))
            if evento["fase"] not in ("fin", "ventana"):
                continue
            fin = evento.get("fin", evento.get("epoch"))
            if comienzo is None:
                raise ValueError("Falta el comienzo de una ventana.")
            memoria = [
                int(m[3]) / 1024
                for m in muestras
                if comienzo <= float(m[0]) + desplazamiento <= fin
            ]
            activas = [
                int(n)
                for epoch, n in conteos
                if comienzo <= float(epoch) + desplazamiento <= fin
            ]
            maximo = evento.get("activas_max", max(activas, default="—"))
            respuestas = sum(r["respuestas"] for r in evento["resultados"])
            estado = "Completa" if evento["completo"] else "Interrumpida"
            if not evento["completo"] and hubo_oom:
                estado = "OOM global confirmado"
            if evento.get("seguridad"):
                estado += f" ({evento['seguridad']})"
            campos = [
                motor,
                str(visitas),
                str(evento.get("work_mem_mb", "—")),
                str(evento["clientes"]),
                str(maximo),
                str(respuestas),
                f"{min(memoria):.2f}" if memoria else "—",
                estado,
            ]
            filas.append("| " + " | ".join(campos) + " |")
    print("\n".join(filas))


if __name__ == "__main__":
    generar()
