"""Ejecuta las celdas piloto de un motor activo en Raspberry A."""

import argparse
import json
from pathlib import Path

import yaml

from runner.matriz import ejecutar

REFERENCIAS = Path("results/raw/validacion/dataset-edge-a-20261127")
TAMANOS = (1_000, 50_000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", choices=("mongo", "postgres"))
    parser.add_argument("--recibos", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()

    for tamano in TAMANOS:
        comparacion = json.loads(
            (REFERENCIAS / f"visitas-{tamano}" / "comparacion.json").read_bytes()
        )
        carga = json.loads((args.recibos / f"{args.motor}-{tamano}.json").read_bytes())
        if carga["motor"] != args.motor or carga["documentos"] != tamano:
            parser.error(
                f"El recibo no corresponde a {args.motor} con {tamano} visitas."
            )
        if carga["dataset_sha256"] != comparacion["dataset_sha256"]:
            parser.error(f"La carga de {tamano} visitas difiere de la referencia.")
        identidad = {
            campo: carga[campo]
            for campo in ("motor", "base", "dataset_id", "dataset_sha256", "documentos")
        }
        for consulta in ("q1", "q2"):
            config = yaml.safe_load(Path(__file__).with_name("base.yaml").read_bytes())
            if tamano == max(TAMANOS):
                config["corrida"]["concurrencias"] = [1, 2, 5]
            campana = {
                "config": config,
                "carga": identidad,
                "consulta": consulta,
                "referencia": comparacion["coincidencias"][consulta],
            }
            destino = args.salida / args.motor / f"visitas-{tamano}" / consulta
            print(f"{args.motor} {tamano} {consulta}", flush=True)
            codigo = ejecutar(destino, campana)
            if codigo:
                return codigo
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
