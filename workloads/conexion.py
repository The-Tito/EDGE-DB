"""Clientes que se ejecutan en la Mac para hablar con el motor activo."""

import os
from contextlib import contextmanager
from pathlib import Path

WORKLOADS = Path(__file__).resolve().parent
MOTORES = ("mongo", "postgres")


@contextmanager
def conectar(motor, base):
    if motor == "mongo":
        from pymongo import MongoClient

        with MongoClient(
            os.environ["EDGE_MONGO_URI"], serverSelectionTimeoutMS=5000
        ) as cliente:
            yield cliente[base]
    else:
        import psycopg
        from psycopg.rows import dict_row

        with psycopg.connect(
            os.environ["EDGE_PG_DSN"],
            dbname=base,
            connect_timeout=5,
            row_factory=dict_row,
        ) as cx:
            yield cx


def leer_sql(archivo):
    return (WORKLOADS / "postgres" / archivo).read_text(encoding="utf-8")
