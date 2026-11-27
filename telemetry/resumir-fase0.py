"""Valida y resume una captura de reposo de la Fase 0."""

import csv
import json
import sys
from itertools import pairwise
from pathlib import Path
from statistics import mean, median


def main():
    with Path(sys.argv[1]).open() as source:
        rows = list(csv.DictReader(source))
    uptime = [float(row["uptime_s"]) for row in rows]
    intervals = [b - a for a, b in pairwise(uptime)]
    if len(rows) != 602 or uptime[-1] - uptime[0] < 600 or min(intervals) <= 0:
        raise SystemExit(
            "Duración, cantidad de muestras o tiempo monotónico inválidos."
        )
    if any(row["engine_rss_kib"] for row in rows):
        raise SystemExit("La prueba de reposo contiene lecturas de RSS del motor.")

    per_core = ["cpu_pct", "cpu0_pct", "cpu1_pct", "cpu2_pct", "cpu3_pct"]
    if any(not 0 <= float(row[key]) <= 100 for row in rows for key in per_core):
        raise SystemExit("Porcentaje de CPU fuera de rango.")

    def values(column):
        return [int(row[column]) for row in rows]

    reads = values("mmc_read_sectors")
    writes = values("mmc_written_sectors")
    oom = values("oom_kill")
    for series in (reads, writes, oom):
        if any(b < a for a, b in pairwise(series)):
            raise SystemExit("Un contador acumulado retrocedió.")
    temperatures = [value / 1000 for value in values("temp_mC")]
    available = [value / 1024 for value in values("mem_available_kib")]

    def limits(series):
        return {"min": min(series), "mediana": median(series), "max": max(series)}

    summary = {
        "muestras": len(rows),
        "duracion_entre_muestras_s": round(uptime[-1] - uptime[0], 2),
        "intervalo_s": {
            name: round(value, 2) for name, value in limits(intervals).items()
        },
        "cpu_ocupada_pct_media": round(mean(float(row["cpu_pct"]) for row in rows), 3),
        "mem_available_mib": limits(available),
        "temp_soc_c": limits(temperatures),
        "arm_hz": limits(values("arm_Hz")),
        "microsd_bytes_leidos": (reads[-1] - reads[0]) * 512,
        "microsd_bytes_escritos": (writes[-1] - writes[0]) * 512,
        "throttled": sorted({row["throttled"] for row in rows}),
        "oom_kill_delta": oom[-1] - oom[0],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
