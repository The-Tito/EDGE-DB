"""Genera prefijos reproducibles y referencias independientes para el extra."""

import argparse
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from dataset.generador import SEMILLA, TAMANOS, exportar, generar_tamanos

CORTES = (*TAMANOS, *range(75_000, 400_001, 25_000))


def referencia(ruta, sha):
    grupos = defaultdict(lambda: [0, 0])
    candidatas = []
    huella = hashlib.sha256()
    with ruta.open("rb") as archivo:
        for linea in archivo:
            huella.update(linea)
            visita = json.loads(linea)
            for med in visita["medicamentos"]:
                if med["duracion_dias"] >= 60:
                    grupo = grupos[int(visita["fecha"][:4]), med["farmaco"]]
                    grupo[0] += med["dosis_mg"] * med["tomas_por_dia"]
                    grupo[1] += 1
            if visita["estado"] == "cerrada" and visita["fecha"].startswith("2026-"):
                candidatas.append(
                    (Decimal(str(visita["resumen"]["imc"])), visita["_id"])
                )
    if huella.hexdigest() != sha:
        raise ValueError("La huella del NDJSON difiere del manifiesto.")
    q1 = [
        {
            "anio": a,
            "farmaco": f,
            "suma": s,
            "conteo": c,
            "promedio": f"{Decimal(s) / c:.9f}",
        }
        for (a, f), (s, c) in sorted(grupos.items())
    ]
    candidatas.sort(key=lambda fila: (-fila[0], fila[1]))
    q2 = [{"_id": i, "imc": f"{imc:.1f}"} for imc, i in candidatas[:1000]]
    resultado = {}
    for nombre, filas in (("q1", q1), ("q2", q2)):
        datos = json.dumps(filas, sort_keys=True, separators=(",", ":")).encode()
        resultado[nombre] = {
            "filas": len(filas),
            "sha256": hashlib.sha256(datos).hexdigest(),
        }
    return {"dataset_sha256": sha, "coincidencias": resultado}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visitas", type=int, nargs="+", choices=CORTES)
    parser.add_argument("--referencias", required=True, type=Path)
    args = parser.parse_args()
    salida = Path("dataset/data")
    salida.mkdir(exist_ok=True)
    args.referencias.mkdir(parents=True, exist_ok=True)
    for n, datos, ajustes in generar_tamanos(SEMILLA, args.visitas, CORTES):
        ruta, sha = exportar(salida, n, datos, ajustes, SEMILLA)
        ref = referencia(ruta / "visitas.ndjson", sha)
        if n == 50000:
            original = Path(
                "results/raw/validacion/dataset-edge-a-20261127/visitas-50000/comparacion.json"
            )
            if ref != json.loads(original.read_bytes()):
                raise ValueError("El control de 50 000 difiere de la matriz original.")
        (args.referencias / f"{n}.json").write_text(json.dumps(ref, indent=2) + "\n")
        print(n, sha, flush=True)


if __name__ == "__main__":
    main()
