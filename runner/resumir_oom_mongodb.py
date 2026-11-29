"""Genera el cuadro del intento de calibración desde los registros físicos."""

import json
from pathlib import Path

base = Path("results/raw/oom-mongodb/edge-a-20261128")
eventos = [json.loads(s) for s in (base / "intentos.jsonl").read_text().splitlines()]
muestras = [s.split() for s in (base / "telemetria.txt").read_text().splitlines()]
print("| Visitas | Clientes | Resultado | Duración observada (s) |")
print("|---:|---:|---|---:|")
for fila in eventos:
    if "respuesta" in fila:
        print(
            f"| {fila['visitas']} | 1 | Válida | {fila['fin'] - fila['inicio']:.2f} |"
        )
incidencia = json.loads((base / "incidencia.json").read_text())
print(
    f"| {incidencia['visitas']} | {incidencia['clientes']} | Interrumpida durante la calibración | — |"
)
print()
print(
    f"La menor memoria disponible registrada fue {min(int(m[3]) for m in muestras) / 1024:.2f} MiB. El máximo RSS registrado de mongod fue {max(int(m[2]) for m in muestras) / 1024:.2f} MiB. El contador permaneció en {muestras[-1][4]} en las muestras recibidas."
)
