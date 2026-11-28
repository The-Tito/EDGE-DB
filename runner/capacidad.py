"""Mide un escalón del extra conservando el protocolo térmico de la matriz."""

import argparse
from pathlib import Path

import yaml

from dataset.capacidad import CORTES
from runner.final import CONFIG
from runner.matriz import ejecutar, leer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", choices=("mongo", "postgres"))
    parser.add_argument("visitas", type=int, choices=CORTES)
    parser.add_argument("consulta", choices=("q1", "q2"))
    parser.add_argument("--clientes", type=int, choices=range(1, 17), default=1)
    parser.add_argument("--repeticiones", type=int, choices=(1, 4, 5), default=1)
    parser.add_argument("--recibo", type=Path, required=True)
    parser.add_argument("--referencia", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    plan = yaml.safe_load(CONFIG.read_bytes())
    recibo = leer(args.recibo)
    ref = leer(args.referencia)
    if (
        recibo["motor"] != args.motor
        or recibo["documentos"] != args.visitas
        or recibo["dataset_id"] != f"visitas-{args.visitas}"
        or recibo["dataset_sha256"] != ref["dataset_sha256"]
    ):
        parser.error("La carga difiere del escalón o del oráculo.")
    corrida = dict(
        plan["corrida"],
        concurrencias=[args.clientes],
        repeticiones=args.repeticiones,
        revisar_primera=False,
        medicion_s=plan["tamanos"][50000]["medicion_s"][args.consulta],
    )
    campana = {
        "consulta": args.consulta,
        "referencia": ref["coincidencias"][args.consulta],
        "config": {
            "uso": "extra_capacidad",
            "dispositivo": plan["dispositivo"],
            "version_motor": plan["versiones"][args.motor],
            "corrida": corrida,
        },
        "carga": {
            k: recibo[k]
            for k in ("motor", "base", "dataset_id", "dataset_sha256", "documentos")
        },
    }
    return ejecutar(args.salida, campana)


if __name__ == "__main__":
    raise SystemExit(main())
