"""Mide la agregación por paciente y día en PostgreSQL."""

import argparse
import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path
from threading import Barrier, Event

from runner.oom_mongodb import HOST, MUESTRA, guardar, oraculo
from workloads.conexion import conectar, leer_sql

BASE = "edge_visitas_400000"
MARCA = "edge-oom-pg-grupos"
SQL = leer_sql("oom_grupos.sql")
MUESTRA_PG = MUESTRA.replace(
    "pidof mongod || true",
    "sudo -n head -n 1 /var/lib/postgresql/17/main/postmaster.pid 2>/dev/null || true",
)
SSH = [
    "ssh",
    "-o",
    "BatchMode=yes",
    "-o",
    "ConnectTimeout=5",
    "-o",
    "ServerAliveInterval=3",
    "-o",
    "ServerAliveCountMax=2",
    HOST,
]
OBSERVER = r"""
sudo -n -u postgres psql -XAt -v ON_ERROR_STOP=1 -d postgres <<'SQL'
SELECT extract(epoch from clock_timestamp()), count(*)
FROM pg_stat_activity
WHERE application_name = 'edge-oom-pg-grupos'
AND state = 'active' AND query LIKE 'WITH grupos AS MATERIALIZED%'
\watch 1
SQL
"""


def preparar(cx, memoria):
    cx.autocommit = True
    cx.execute("SELECT set_config('application_name', %s, false)", (MARCA,))
    cx.execute("SELECT set_config('work_mem', %s, false)", (f"{memoria}MB",))
    cx.execute("SET statement_timeout = '55s'")


def consultar(cx, visitas, grupos):
    resultado = cx.execute(SQL, (visitas,)).fetchone()
    if resultado["visitas"] != visitas or resultado["grupos"] != grupos:
        raise ValueError("La respuesta no coincide con el oráculo.")
    return resultado


def muestra(ruta):
    with ruta.open() as f:
        filas = f.readlines()
    if not filas:
        return None
    campos = filas[-1].split()
    return int(campos[1]), int(campos[4]), int(campos[5]), campos[6]


def revisar(ruta, inicial):
    actual = muestra(ruta)
    if actual is None or time.time() - ruta.stat().st_mtime > 6:
        return "silencio de telemetría"
    if actual[:2] != inicial[:2]:
        return "cambió el PID del postmaster o el contador OOM"
    if actual[2] >= 70000 or actual[3] != "throttled=0x0":
        return "límite térmico o de firmware"
    return None


def enfriar(ruta, inicial):
    inicio = time.monotonic()
    seguidas = 0
    while seguidas < 3:
        motivo = revisar(ruta, inicial)
        if motivo:
            raise RuntimeError(motivo)
        if time.monotonic() - inicio > 90:
            raise RuntimeError("No se alcanzó la banda térmica inicial.")
        seguidas = seguidas + 1 if muestra(ruta)[2] <= 46000 else 0
        time.sleep(1.1)


def escaladas(archivo, ruta, inicial, visitas, grupos, memoria):
    for clientes in range(1, 6):
        enfriar(ruta, inicial)
        plazo = []
        barrera = Barrier(
            clientes + 1, action=lambda plazo=plazo: plazo.append(time.monotonic() + 60)
        )
        parar = Event()

        def cliente(barrera, parar, plazo):
            respuestas = 0
            try:
                with conectar("postgres", BASE) as cx:
                    preparar(cx, memoria)
                    barrera.wait(timeout=15)
                    while not parar.is_set() and time.monotonic() < plazo[0]:
                        consultar(cx, visitas, grupos)
                        respuestas += 1
            except Exception as error:  # noqa: BLE001 - preservar los fallos observados
                parar.set()
                return {
                    "respuestas": respuestas,
                    "error": str(error),
                    "codigo": getattr(error, "sqlstate", None),
                }
            return {"respuestas": respuestas}

        evento = {
            "fase": "ventana",
            "work_mem_mb": memoria,
            "clientes": clientes,
            "inicio": time.time(),
        }
        guardar(archivo, dict(evento, fase="inicio"))
        print(f"PostgreSQL: {memoria} MB, {clientes} clientes", flush=True)
        with ThreadPoolExecutor(max_workers=clientes) as pool:
            tareas = [
                pool.submit(cliente, barrera, parar, plazo) for _ in range(clientes)
            ]
            barrera.wait(timeout=15)
            causa = None
            while not all(tarea.done() for tarea in tareas):
                causa = causa or revisar(ruta, inicial)
                if causa:
                    parar.set()
                    break
                wait(tareas, timeout=0.6)
            resultados = [tarea.result() for tarea in tareas]
        completo = causa is None and all(
            r["respuestas"] and "error" not in r for r in resultados
        )
        guardar(
            archivo,
            dict(
                evento,
                fin=time.time(),
                completo=completo,
                resultados=resultados,
                seguridad=causa,
            ),
        )
        if not completo:
            return False
    return True


def calibrar(destino, archivo, visitas, grupos, ruta, inicial, candidatos):
    elegido = None
    for memoria in candidatos:
        enfriar(ruta, inicial)
        with conectar("postgres", BASE) as cx:
            preparar(cx, memoria)
            comienzo = time.time()
            resultado = consultar(cx, visitas, grupos)
            (plan,) = (
                cx.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + SQL, (visitas,))
                .fetchone()
                .values()
            )
        motivo = revisar(ruta, inicial)
        if motivo:
            raise RuntimeError(motivo)
        (destino / f"plan-{memoria}mb.json").write_text(
            json.dumps(plan, indent=2) + "\n"
        )
        temporal = plan[0]["Plan"].get("Temp Written Blocks", 0)
        guardar(
            archivo,
            {
                "fase": "calibracion",
                "work_mem_mb": memoria,
                "inicio": comienzo,
                "fin": time.time(),
                "resultado": resultado,
                "temp_written_blocks": temporal,
            },
        )
        elegido = memoria
        if not temporal:
            break
    return elegido


def ejecutar(destino, visitas, solo_original, solo_presion):
    grupos = oraculo()[visitas]
    ruta = destino / "telemetria.txt"
    with (
        (destino / "intentos.jsonl").open("w") as eventos,
        ruta.open("w") as datos,
        (destino / "telemetria.stderr.txt").open("w") as errores,
        (destino / "activas.log").open("w") as activas,
    ):
        procesos = [
            subprocess.Popen([*SSH, MUESTRA_PG], stdout=datos, stderr=errores),
            subprocess.Popen([*SSH, OBSERVER], stdout=activas, stderr=errores),
        ]
        try:
            time.sleep(2.5)
            inicial = muestra(ruta)
            if not inicial or not inicial[0]:
                raise RuntimeError("Falta la telemetría inicial de PostgreSQL.")
            guardar(
                eventos,
                {
                    "fase": "config",
                    "visitas": visitas,
                    "pid": inicial[0],
                    "oom_inicial": inicial[1],
                    "ventana_s": 60,
                },
            )
            if solo_presion:
                completo = True
            else:
                calibrar(destino, eventos, visitas, grupos, ruta, inicial, (2,))
                completo = escaladas(eventos, ruta, inicial, visitas, grupos, 2)
            if completo and not solo_original:
                memoria = calibrar(
                    destino, eventos, visitas, grupos, ruta, inicial, (8, 16, 32, 64)
                )
                escaladas(eventos, ruta, inicial, visitas, grupos, memoria)
        finally:
            for proceso in procesos:
                proceso.terminate()
            for proceso in procesos:
                proceso.wait(timeout=8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--visitas", required=True, type=int, choices=(50000, 100000))
    parser.add_argument("--solo-original", action="store_true")
    parser.add_argument("--solo-presion", action="store_true")
    args = parser.parse_args()
    ejecutar(args.salida, args.visitas, args.solo_original, args.solo_presion)
