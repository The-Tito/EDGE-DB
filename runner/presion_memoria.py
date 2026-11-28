"""Ejecuta Q2 con 400 000 visitas y detiene la escalada ante el primer fallo."""

import argparse
import json
from pathlib import Path

import yaml

from runner.final import CONFIG
from runner.matriz import ejecutar

CLIENTES = (1, 2, 4, 8, 16)


def escalar(salida, recibo, referencia):
    if (
        recibo["motor"] != "mongo"
        or recibo["documentos"] != 400000
        or recibo["dataset_sha256"] != referencia["dataset_sha256"]
    ):
        raise ValueError("El recibo difiere del corpus verificado para el ensayo.")
    plan = yaml.safe_load(CONFIG.read_bytes())
    for clientes in CLIENTES:
        fases = dict(
            plan["corrida"],
            concurrencias=[clientes],
            repeticiones=1,
            revisar_primera=False,
            medicion_s=60,
            timeout_consulta_s=30,
        )
        campana = {
            "consulta": "q2",
            "referencia": referencia["coincidencias"]["q2"],
            "config": {
                "uso": "extra_presion_memoria",
                "dispositivo": plan["dispositivo"],
                "version_motor": plan["versiones"]["mongo"],
                "corrida": fases,
            },
            "carga": {
                k: recibo[k]
                for k in ("motor", "base", "dataset_id", "dataset_sha256", "documentos")
            },
        }
        print(f"Q2 · 400 000 visitas · {clientes} clientes", flush=True)
        resultado = ejecutar(salida / f"c{clientes}", campana)
        if resultado:
            return resultado
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--recibo", required=True, type=Path)
    parser.add_argument("--referencia", required=True, type=Path)
    args = parser.parse_args()
    return escalar(
        args.salida,
        json.loads(args.recibo.read_bytes()),
        json.loads(args.referencia.read_bytes()),
    )


if __name__ == "__main__":
    raise SystemExit(main())
