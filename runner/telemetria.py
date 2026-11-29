"""Recoge las muestras de la Pi sin usar su reloj civil para delimitar la carga."""

import csv
import math
import shlex
import subprocess
import sys
import time
from contextlib import contextmanager
from functools import reduce
from operator import or_
from pathlib import Path
from statistics import mean

MUESTREADOR = Path(__file__).resolve().parents[1] / "telemetry" / "muestreador.sh"

ESTADO = r"""
set -e
. /etc/os-release
printf '%s\n' "$(hostname)" "$PRETTY_NAME" "$(uname -r)" "$(uname -m)"
tr -d '\000' </proc/device-tree/model
printf '\n'
cat /proc/sys/kernel/random/boot_id /sys/class/thermal/thermal_zone0/temp
awk '/^MemAvailable:/ {print $2}' /proc/meminfo
awk '/^oom_kill / {print $2}' /proc/vmstat
sudo -n vcgencmd get_throttled
"""


def ssh(host, comando):
    return [
        "ssh",
        "-oBatchMode=yes",
        "-oConnectTimeout=5",
        "-oServerAliveInterval=5",
        "--",
        host,
        comando,
    ]


def estado(host):
    campos = (
        "hostname",
        "os_version",
        "kernel_version",
        "arquitectura",
        "modelo",
        "boot_id",
        "temp_mC",
        "mem_available_kib",
        "oom_kill",
        "throttled",
    )
    salida = subprocess.check_output(ssh(host, ESTADO), text=True, timeout=12)
    valores = dict(zip(campos, salida.splitlines(), strict=True))
    for campo in ("temp_mC", "mem_available_kib", "oom_kill"):
        valores[campo] = int(valores[campo])
    valores["throttled"] = valores["throttled"].removeprefix("throttled=")
    return valores


def reloj(host, ruta):
    """Conserva la sonda de RTT y de desfase civil del protocolo."""
    with ruta.open("wb") as destino:
        subprocess.run(
            [sys.executable, "-m", "telemetry.red", host],
            stdout=destino,
            check=True,
            timeout=20,
        )
    with ruta.open(newline="", encoding="utf-8") as archivo:
        muestra = min(
            csv.DictReader(archivo), key=lambda fila: int(fila["ida_vuelta_ns"])
        )
    punto_medio = (int(muestra["envio_mac_ns"]) + int(muestra["recepcion_mac_ns"])) // 2
    return {
        "rtt_ssh_min_ns": int(muestra["ida_vuelta_ns"]),
        "desfase_pi_menos_mac_ns": int(muestra["pi_ns"]) - punto_medio,
    }


def ancla_uptime(host):
    sondas = []
    for _ in range(3):
        antes = time.monotonic()
        salida = subprocess.check_output(
            ssh(host, "cat /proc/uptime"), text=True, timeout=6
        )
        despues = time.monotonic()
        punto_medio = (antes + despues) / 2
        sondas.append(
            {
                "rtt_s": despues - antes,
                "monotonic_mac_s": punto_medio,
                "uptime_pi_s": float(salida.split()[0]),
            }
        )
    return min(sondas, key=lambda muestra: muestra["rtt_s"])


@contextmanager
def muestrear(host, segundos, motor, carpeta):
    """Ejecuta el muestreador desde tmpfs y recupera el CSV al terminar."""
    remoto = r"""
set -eu
directorio=$(mktemp -d /dev/shm/edge-runner.XXXXXXXX)
limpiar() { find "$directorio" -depth -delete; }
trap limpiar EXIT
cat > "$directorio/muestreador.sh"
codigo=0
sudo -n bash "$directorio/muestreador.sh" "$1" "$directorio/muestras.csv" "$2" || codigo=$?
if [[ -f "$directorio/muestras.csv" ]]; then
    cat "$directorio/muestras.csv"
fi
exit "$codigo"
"""
    proceso_motor = "mongod" if motor == "mongo" else "postgres"
    comando = shlex.join(
        ["bash", "-c", remoto, "muestreador", str(math.ceil(segundos)), proceso_motor]
    )
    with (
        (carpeta / "telemetria.csv").open("wb") as salida,
        (carpeta / "telemetria.stderr.txt").open("wb") as error,
        MUESTREADOR.open("rb") as programa,
        subprocess.Popen(
            ssh(host, comando), stdin=programa, stdout=salida, stderr=error
        ) as proceso,
    ):
        try:
            yield
        finally:
            try:
                codigo = proceso.wait(timeout=segundos + 15)
            except subprocess.TimeoutExpired:
                proceso.kill()
                proceso.wait()
                raise
            if codigo:
                raise subprocess.CalledProcessError(codigo, proceso.args)


@contextmanager
def transmitir(host, segundos, motor, carpeta, costo=False):
    """Recibe filas en la Mac mientras la Pi toma las muestras."""
    motor = "mongod" if motor == "mongo" else "postgres"
    orden = ["sudo", "-n", "bash", "-s", "--", str(math.ceil(segundos)), "-", motor]
    if costo:
        orden.append("costo")
    comando = shlex.join(orden)
    with (
        MUESTREADOR.open("rb") as programa,
        (carpeta / "telemetria.csv").open("wb") as salida,
        (carpeta / "telemetria.stderr.txt").open("wb") as error,
        subprocess.Popen(
            ssh(host, comando), stdin=programa, stdout=salida, stderr=error
        ) as proceso,
    ):
        try:
            yield proceso
        finally:
            if proceso.poll() is None:
                proceso.terminate()
                try:
                    proceso.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proceso.kill()
                    proceso.wait()


def resumir(ruta, anclas, inicio, fin):
    limites = []
    for ancla in anclas:
        centro = ancla["uptime_pi_s"] - ancla["monotonic_mac_s"]
        margen = ancla["rtt_s"] / 2 + 0.01
        limites.append((centro - margen, centro + margen))
    inferior = max(limite[0] for limite in limites)
    superior = min(limite[1] for limite in limites)
    if inferior > superior:
        raise ValueError("Las dos sondas de uptime no permiten alinear la ventana.")
    # Se usan solo muestras interiores incluso con el error de alineación.
    inicio_pi, fin_pi = inicio + superior, fin + inferior
    with ruta.open(newline="", encoding="utf-8") as archivo:
        muestras = [
            fila
            for fila in csv.DictReader(archivo)
            if inicio_pi <= float(fila["uptime_s"]) <= fin_pi
        ]
    if len(muestras) < 2 or any(not fila["engine_rss_kib"] for fila in muestras):
        raise ValueError(
            "La medición requiere dos muestras de telemetría con el motor activo."
        )
    primera, ultima = muestras[0], muestras[-1]
    # La CPU de la primera muestra pertenece en parte al intervalo anterior.
    cpu = [float(fila["cpu_pct"]) for fila in muestras[1:]]
    flags = reduce(or_, (int(fila["throttled"], 16) for fila in muestras), 0)
    valores = {
        "cpu_percent_mean": mean(cpu),
        "cpu_percent_max": max(cpu),
        "rss_max_mb": max(int(fila["engine_rss_kib"]) for fila in muestras)
        * 1024
        / 1e6,
        "available_memory_min_mb": min(
            int(fila["mem_available_kib"]) for fila in muestras
        )
        * 1024
        / 1e6,
        "io_read_bytes": (
            int(ultima["mmc_read_sectors"]) - int(primera["mmc_read_sectors"])
        )
        * 512,
        "io_write_bytes": (
            int(ultima["mmc_written_sectors"]) - int(primera["mmc_written_sectors"])
        )
        * 512,
        "temperature_max_c": max(int(fila["temp_mC"]) for fila in muestras) / 1000,
        "cpu_frequency_mean_mhz": mean(int(fila["arm_Hz"]) for fila in muestras) / 1e6,
        "throttling_flags": hex(flags),
    }
    intervalo = {
        "inicio_medido_uptime_pi_s": inicio_pi,
        "fin_medido_uptime_pi_s": fin_pi,
        "primera_muestra_uptime_pi_s": float(primera["uptime_s"]),
        "ultima_muestra_uptime_pi_s": float(ultima["uptime_s"]),
        "muestras": len(muestras),
        "desfase_uptime_menos_monotonic_s": [inferior, superior],
    }
    return valores, intervalo
