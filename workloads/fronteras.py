"""Genera un caso funcional con fronteras de fechas, dosis y Top-1000."""

import argparse
import hashlib
import json
from pathlib import Path


def medicamento(farmaco, dias, dosis, tomas):
    return {
        "farmaco": farmaco,
        "duracion_dias": dias,
        "dosis_mg": dosis,
        "tomas_por_dia": tomas,
    }


def visita(ident, fecha, imc, *medicamentos, estado="cerrada"):
    return {
        "_id": ident,
        "fecha": fecha,
        "estado": estado,
        "resumen": {"imc": imc},
        "medicamentos": list(medicamentos),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path)
    salida = parser.parse_args().salida
    salida.mkdir()
    filas = [
        visita(
            1,
            "2026-01-01T00:00:00Z",
            31.1,
            medicamento("A", 60, 10, 2),
            medicamento("B", 59, 80, 2),
        ),
        visita(
            2,
            "2026-06-01T00:00:00Z",
            36.1,
            medicamento("A", 90, 5, 3),
            medicamento("B", 61, 50, 1),
        ),
        visita(3, "2026-08-01T00:00:00Z", 36.1),
        visita(4, "2026-09-01T00:00:00Z", 90, estado="abierta"),
        visita(5, "2025-12-31T23:59:59Z", 92, medicamento("A", 75, 25, 2)),
        visita(6, "2027-01-01T00:00:00Z", 95),
        visita(10, "2026-12-31T23:59:59Z", 25, medicamento("A", 60, 2, 1)),
    ]
    filas.extend(visita(ident, "2026-10-01T00:00:00Z", 25) for ident in range(11, 1010))
    contenido = (
        "\n".join(json.dumps(fila, separators=(",", ":")) for fila in filas) + "\n"
    ).encode()
    manifiesto = {
        "dataset_id": "fronteras-q1-q2",
        "documentos": 1006,
        "bytes_ndjson": len(contenido),
        "sha256": hashlib.sha256(contenido).hexdigest(),
        "q1": {
            "grupos": [
                {"anio": 2025, "farmaco": "A", "medicamentos": 1},
                {"anio": 2026, "farmaco": "A", "medicamentos": 3},
                {"anio": 2026, "farmaco": "B", "medicamentos": 1},
            ],
        },
        "q2": {"visitas_candidatas": 1003},
    }
    (salida / "visitas.ndjson").write_bytes(contenido)
    (salida / "manifiesto.json").write_text(
        json.dumps(manifiesto, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
