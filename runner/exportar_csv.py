"""Une los CSV de una campaña en un solo archivo con el esquema del playbook §12.2."""

import argparse
import csv
import sys
from pathlib import Path

from runner.minimo import CSV_COLUMNAS


def filas(campana):
    """Lee todos los matriz.csv de la campaña y comprueba su cabecera y sus identificadores."""
    resultado = []
    ids = set()
    rutas = sorted(campana.rglob("matriz.csv"))
    if not rutas:
        raise ValueError(f"No hay archivos matriz.csv en {campana}.")
    for ruta in rutas:
        with ruta.open(newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            if lector.fieldnames != CSV_COLUMNAS:
                raise ValueError(f"{ruta} no tiene las 35 columnas del playbook §12.2.")
            for fila in lector:
                if fila["run_id"] in ids:
                    raise ValueError(f"Intento duplicado: {fila['run_id']}.")
                ids.add(fila["run_id"])
                resultado.append(fila)
    return sorted(resultado, key=lambda f: (f["timestamp_start"], f["run_id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "campana", type=Path, help="Carpeta de la campaña en results/raw/matriz/"
    )
    args = parser.parse_args()
    try:
        datos = filas(args.campana)
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    escritor = csv.DictWriter(sys.stdout, CSV_COLUMNAS, lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(datos)


if __name__ == "__main__":
    main()
