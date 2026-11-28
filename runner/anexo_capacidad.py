"""Genera las tablas y curvas del extra desde los metadatos físicos."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median, quantiles

from runner.graficar import MOTORES, plt

BASE = Path("results/raw/capacidad/edge-a-20261127")
FIGURAS = Path("results/figures/capacidad-edge-a")
TABLAS = Path("report/tablas/capacidad.md")
METRICAS = (
    ("throughput_qps", 1),
    ("latency_p95_ms", 1),
    ("cpu_percent_mean", 1),
    ("available_memory_min_mb", 1),
    ("io_write_bytes", 1e6),
    ("temperature_max_c", 1),
)


def intervalo(valores):
    if not valores:
        return "—"
    centro = f"{median(valores):.2f}"
    if len(valores) == 1:
        return centro
    q1, _, q3 = quantiles(valores, n=4, method="inclusive")
    return f"{centro} [{q1:.2f}–{q3:.2f}]"


def leer():
    grupos = defaultdict(list)
    ids = set()
    for matriz in sorted(BASE.rglob("matriz.csv")):
        with matriz.open() as archivo:
            for fila in csv.DictReader(archivo):
                identificador = fila["run_id"]
                meta = json.loads(
                    (matriz.parent / identificador / "meta.json").read_bytes()
                )
                if identificador in ids or meta["status"] != fila["status"]:
                    raise ValueError(
                        f"Intento duplicado o estado discrepante en {identificador}"
                    )
                ids.add(identificador)
                bloque = matriz.relative_to(BASE).parts[0]
                clave = (
                    meta["carga"]["motor"],
                    meta["consulta"],
                    bloque,
                    meta["carga"]["documentos"],
                    meta["concurrencia"],
                )
                grupos[clave].append(meta)
    if ids != {p.parent.name for p in BASE.rglob("meta.json")}:
        raise ValueError("Hay metadatos sin fila de matriz.")
    return grupos


def generar():
    grupos = leer()
    intentos = [m for grupo in grupos.values() for m in grupo]
    estados = Counter(m["status"] for m in intentos)
    texto = [
        "# Resultados por condición",
        "",
        (
            f"{len(intentos)} intentos físicos. Completados: {estados['completed']}. "
            f"Fallidos: {estados['failed']}. Interrumpidos: {estados['interrupted']}."
        ),
        "",
        (
            "Los corchetes muestran los cuartiles inclusivos Q1–Q3 alrededor de la mediana "
            "entre corridas válidas. Con una sola corrida se muestra el valor individual. "
            "Cada fila agrupa controles, sondeos y confirmaciones del mismo montaje y condición. "
            "RAM es el mínimo disponible por corrida, CPU es el uso medio, escritura es el total "
            "de la microSD durante la ventana y temperatura es el máximo del SoC."
        ),
        "",
    ]
    lecturas = [
        m["estado_final"]["oom_kill"]
        for m in intentos
        if "oom_kill" in m.get("estado_final", {})
    ]
    texto += [
        (
            f"El contador final de OOM estuvo disponible en {len(lecturas)} intentos. "
            f"El mayor valor registrado fue {max(lecturas)}."
        ),
        "",
    ]
    recibos = [json.loads(p.read_bytes()) for p in (BASE / "recibos").glob("*.json")]
    FIGURAS.mkdir(parents=True, exist_ok=True)
    for consulta in ("q1", "q2"):
        fig, axes = plt.subplots(2, 2, figsize=(10, 6.8), layout="constrained")
        fig.suptitle(
            f"Raspberry A · {consulta.upper()} · mediana y cuartiles de corridas válidas"
        )
        for motor, (nombre, color) in MOTORES.items():
            carga = max(r["documentos"] for r in recibos if r["motor"] == motor)
            texto += [
                f"## {nombre} · {consulta.upper()}",
                "",
                f"Mayor volumen con recibo de carga y verificación del motor: {carga:,} visitas.",
                "",
                "| Bloque | Visitas | Clientes | Válidas/intentos | Consultas/s | P95 (ms) | CPU (%) | RAM (MB) | Escritura (MB) | Temp. (°C) |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
            for (m, q, bloque, visitas, clientes), grupo in sorted(grupos.items()):
                if (m, q) != (motor, consulta):
                    continue
                validas = [x["metricas"] for x in grupo if x["status"] == "completed"]
                fila = [
                    bloque,
                    str(visitas),
                    str(clientes),
                    f"{len(validas)}/{len(grupo)}",
                ]
                for campo, divisor in METRICAS:
                    fila.append(intervalo([x[campo] / divisor for x in validas]))
                texto.append("| " + " | ".join(fila) + " |")
            texto.append("")
            for columna, bloque in enumerate(
                ("reanudado" if motor == "mongo" else "inicial", "concurrencia")
            ):
                for indice, (campo, _) in enumerate(METRICAS[:2]):
                    eje = axes[indice, columna]
                    puntos = []
                    for (m, q, b, n, c), grupo in grupos.items():
                        if (m, q, b) != (motor, consulta, bloque) or (
                            columna == 0 and c != 1
                        ):
                            continue
                        valores = [
                            x["metricas"][campo]
                            for x in grupo
                            if x["status"] == "completed"
                        ]
                        if valores:
                            puntos.append((n / 1000 if columna == 0 else c, valores))
                    puntos.sort()
                    xs = [x for x, _ in puntos]
                    ys = [median(v) for _, v in puntos]
                    eje.plot(xs, ys, marker="o", color=color, label=nombre)
                    for x, valores in puntos:
                        if len(valores) > 1:
                            bajo, _, alto = quantiles(valores, n=4, method="inclusive")
                            eje.vlines(x, bajo, alto, color=color, linewidth=3)
                    eje.set_xlabel(
                        "Visitas (miles) · un cliente"
                        if columna == 0
                        else "Clientes · 50 mil visitas"
                    )
                    eje.set_ylabel(
                        "Consultas por segundo" if indice == 0 else "P95 (ms)"
                    )
                    eje.grid(alpha=0.2)
        axes[0, 0].legend()
        fig.savefig(FIGURAS / f"{consulta}.png", dpi=165)
        plt.close(fig)
    texto += [
        "## Estados y soporte de P99 por condición",
        "",
        (
            "Respuestas indica el mínimo y máximo de consultas completas por corrida válida. "
            "Las causas corresponden a los metadatos originales."
        ),
        "",
        "| Motor | Consulta | Bloque | Visitas | Clientes | Fallidas | Interrumpidas | Respuestas | P99 (ms) | Causas |",
        "|---|---|---|---:|---:|---:|---:|---|---:|---|",
    ]
    for (motor, consulta, bloque, visitas, clientes), grupo in sorted(grupos.items()):
        estados = Counter(x["status"] for x in grupo)
        validas = [x for x in grupo if x["status"] == "completed"]
        respuestas = [x["consultas_completas"] for x in validas]
        causas = Counter(x["causa"] for x in grupo if x.get("causa"))
        fila = [
            MOTORES[motor][0],
            consulta.upper(),
            bloque,
            str(visitas),
            str(clientes),
            str(estados["failed"]),
            str(estados["interrupted"]),
            f"{min(respuestas)}–{max(respuestas)}" if respuestas else "—",
            intervalo([x["metricas"]["latency_p99_ms"] for x in validas]),
            " / ".join(f"{n} × {causa}" for causa, n in sorted(causas.items())) or "—",
        ]
        texto.append("| " + " | ".join(fila) + " |")
    TABLAS.parent.mkdir(parents=True, exist_ok=True)
    TABLAS.write_text("\n".join(texto).rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    generar()
