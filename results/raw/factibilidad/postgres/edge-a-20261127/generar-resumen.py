import csv
import json
import statistics
from itertools import pairwise
from pathlib import Path

evidence = Path("results/raw/factibilidad/postgres/edge-a-20261127")
summary = {}
expected = {
    "q1": ["2025|A|50|1", "2026|A|35|2", "2026|B|50|1", ""],
    "q2": ["2|36", "3|36", "1|31", ""],
}
for phase, count in [("reposo", 121), ("q1", 15), ("q2", 15)]:
    with (evidence / f"{phase}.csv").open() as sample_file:
        rows = list(csv.DictReader(sample_file))
    assert len(rows) == count
    oom_counts = [int(row["oom_kill"]) for row in rows]
    throttled = sorted({row["throttled"] for row in rows})
    assert all(float(b["uptime_s"]) > float(a["uptime_s"]) for a, b in pairwise(rows))
    available = [int(row["mem_available_kib"]) / 1024 for row in rows]
    rss = [int(row["engine_rss_kib"]) / 1024 for row in rows]
    pss = [
        int(line.split()[1]) / 1024
        for line in (evidence / f"pss-{phase}.txt").read_text().splitlines()
    ]
    assert pss
    result = {
        "muestras": count,
        "duracion_entre_muestras_s": round(
            float(rows[-1]["uptime_s"]) - float(rows[0]["uptime_s"]), 3
        ),
        "mem_disponible_mediana_mib": round(statistics.median(available), 2),
        "mem_disponible_min_mib": round(min(available), 2),
        "rss_sumado_mediana_mib": round(statistics.median(rss), 2),
        "pss_puntual_mib": round(sum(pss), 2),
        "oom_kill_incremento": max(oom_counts) - min(oom_counts),
        "flags_throttled": throttled,
    }
    if phase in expected:
        actual = (evidence / f"{phase}-salida.txt").read_text().splitlines()
        assert actual == expected[phase] * 72, (phase, actual[:10], len(actual))
        result["ejecuciones_validadas"] = 72
    summary[phase] = result
(evidence / "resumen.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
