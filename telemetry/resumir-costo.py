"""Resume en la Mac la comparación de T-08 guardada en tmpfs por la Pi."""

import csv
import sys
from itertools import groupby, pairwise
from pathlib import Path
from statistics import median


def leer(ruta):
    with ruta.open() as archivo:
        return list(csv.DictReader(archivo))


carpeta = Path(sys.argv[1])
for ventana, grupo in groupby(leer(carpeta / "costo.csv"), key=lambda r: r["ventana"]):
    filas = list(grupo)
    inicio, fin = filas[0], filas[-1]
    total = int(fin["total_ticks"]) - int(inicio["total_ticks"])
    libre = int(fin["idle_iowait_ticks"]) - int(inicio["idle_iowait_ticks"])
    rss = [int(r["rss_proceso_kib"]) for r in filas[1:-1] if r["rss_proceso_kib"]]
    print(ventana, f"CPU {100 * (total - libre) / total:.3f} %", end="; ")
    print(f"RSS mediana {median(rss):g} KiB" if rss else "sin proceso medido")

serie = leer(carpeta / "muestras.csv")
intervalos = [float(b["uptime_s"]) - float(a["uptime_s"]) for a, b in pairwise(serie)]
print(
    f"{len(serie)} muestras; intervalo mínimo/mediana/máximo (s): "
    f"{min(intervalos):.2f}/{median(intervalos):.2f}/{max(intervalos):.2f}"
)
