"""Genera figuras comparativas a partir del consolidado de la matriz."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

GRUPOS = {
    "rendimiento": (
        ("throughput_qps", "Consultas/s"),
        ("latency_p50_ms", "P50 (ms)"),
        ("latency_p95_ms", "P95 (ms)"),
        ("latency_p99_ms", "P99 (ms)"),
    ),
    "recursos": (
        ("cpu_percent_mean", "CPU media (%)"),
        ("cpu_percent_max", "CPU máxima (%)"),
        ("rss_max_mb", "RSS máximo (MB)"),
        ("available_memory_min_mb", "Memoria disponible mínima (MB)"),
        ("io_read_bytes", "Lectura (MB)"),
        ("io_write_bytes", "Escritura (MB)"),
    ),
    "termica": (
        ("temperature_max_c", "Temperatura máxima (°C)"),
        ("cpu_frequency_mean_mhz", "Frecuencia media (MHz)"),
    ),
}
MOTORES = {"mongo": ("MongoDB", "#245c4b"), "postgres": ("PostgreSQL", "#35558e")}


def graficar(celdas, destino):
    condiciones = list(
        dict.fromkeys((c["visitas"], c["consulta"], c["clientes"]) for c in celdas)
    )
    etiquetas = [
        f"{visitas // 1000} mil\n{consulta.upper()} · C{clientes}"
        for visitas, consulta, clientes in condiciones
    ]
    por_celda = {
        (c["motor"], c["visitas"], c["consulta"], c["clientes"]): c for c in celdas
    }
    for grupo, metricas in GRUPOS.items():
        fig, ejes = plt.subplots(
            len(metricas) // 2,
            2,
            figsize=(12, 2.9 * (len(metricas) // 2)),
            squeeze=False,
            layout="constrained",
        )
        fig.suptitle("Raspberry A · Medianas por celda")
        for eje, (metrica, etiqueta) in zip(ejes.flat, metricas, strict=True):
            for motor, (nombre, color) in MOTORES.items():
                datos = [por_celda[(motor, *c)] for c in condiciones]
                valores = [c["metricas"][metrica]["mediana"] for c in datos]
                if metrica.startswith("io_"):
                    valores = [v / 1e6 if v is not None else None for v in valores]
                ajuste = -0.17 if motor == "mongo" else 0.17
                x = [i + ajuste for i, v in enumerate(valores) if v is not None]
                y = [v for v in valores if v is not None]
                eje.scatter(x, y, label=nombre, color=color)
                if metrica == "latency_p99_ms":
                    limitadas = [
                        (i + ajuste, valores[i])
                        for i, c in enumerate(datos)
                        if c["p99_soporte_limitado"]
                    ]
                    if limitadas:
                        lx, ly = zip(*limitadas, strict=True)
                        eje.scatter(lx, ly, marker="x", color="black", zorder=3)
            eje.set_ylabel(etiqueta)
            eje.set_xticks(range(len(etiquetas)), etiquetas, fontsize=8)
            eje.grid(axis="y", alpha=0.25)
            eje.set_axisbelow(True)
            if grupo == "rendimiento":
                eje.set_yscale("log")
        ejes.flat[0].legend(loc="best", fontsize=8)
        if grupo == "rendimiento":
            ejes.flat[-1].set_title(
                "× indica una repetición con menos de 100 respuestas", fontsize=9
            )
        fig.savefig(destino / f"{grupo}.pdf")
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consolidado", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    resumen = json.loads(args.consolidado.read_bytes())
    if resumen["faltantes"]:
        parser.error("Las figuras finales requieren la matriz completa.")
    args.destino.mkdir(parents=True, exist_ok=True)
    graficar(resumen["celdas"], args.destino)


if __name__ == "__main__":
    main()
