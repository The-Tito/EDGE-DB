"""Ejecuta una campaña de la matriz final de Raspberry A según D-48."""

import argparse
import signal
from pathlib import Path

import yaml

from runner.matriz import ejecutar, interrumpir_coordinador, leer, preparar_campana
from workloads.verificar import CONSULTAS

CONFIG = Path(__file__).with_suffix(".yaml")
REFERENCIAS = CONFIG.resolve().parents[1] / (
    "results/raw/validacion/dataset-edge-a-20261127"
)


def main():
    plan = yaml.safe_load(CONFIG.read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", choices=plan["versiones"])
    parser.add_argument("--visitas", type=int, choices=plan["tamanos"], required=True)
    parser.add_argument("--consulta", choices=CONSULTAS, required=True)
    parser.add_argument("--carga", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--revisada", metavar="RUN_ID")
    args = parser.parse_args()

    dataset = f"visitas-{args.visitas}"
    tamano = plan["tamanos"][args.visitas]
    config = {
        "uso": plan["uso"],
        "dispositivo": plan["dispositivo"],
        "version_motor": plan["versiones"][args.motor],
        "corrida": dict(
            plan["corrida"],
            concurrencias=tamano["concurrencias"],
            medicion_s=tamano["medicion_s"][args.consulta],
        ),
    }
    try:
        recibo = leer(args.carga)
        if (
            recibo["motor"] != args.motor
            or recibo["dataset_id"] != dataset
            or recibo["documentos"] != args.visitas
        ):
            parser.error(
                "El recibo no corresponde al motor y al dataset seleccionados."
            )
        comparacion = leer(REFERENCIAS / dataset / "comparacion.json")
        campana = preparar_campana(config, recibo, comparacion, args.consulta, parser)
        salida = args.salida / args.motor / dataset / args.consulta
        return ejecutar(salida, campana, revisada=args.revisada)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrumpir_coordinador)
    raise SystemExit(main())
