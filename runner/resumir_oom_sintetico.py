"""Verifica el OOM global y genera el cuadro del anexo desde la evidencia."""

import re
from pathlib import Path

BASE = Path("results/raw/oom-sintetico/edge-a-20261128")


def leer(nombre):
    return (BASE / nombre).read_text(encoding="utf-8")


def generar():
    escalones = leer("escalones.log")
    kernel = leer("kernel.log")
    inicial, final = (leer(f"estado-{fase}.txt") for fase in ("inicial", "final"))
    pid = re.search(r"^carga pid=(\d+) oom_score_adj=1000$", escalones, re.MULTILINE)[1]
    anon = re.search(rf"\bKilled process {pid}\b[^\n]*anon-rss:(\d+)kB", kernel)
    eventos = [
        re.search(r"^oom_kill (\d+)$", texto, re.MULTILINE)[1]
        for texto in (inicial, final)
    ]
    arranques = [
        re.search(r"^[\da-f-]{36}$", texto, re.MULTILINE)[0]
        for texto in (inicial, final)
    ]
    solicitud, ram = re.findall(
        r"^solicitud mib=(\d+) disponible_kib=(\d+)$", escalones, re.MULTILINE
    )[-1]
    completo, ram_completo = re.findall(
        r"^completo mib=(\d+) disponible_kib=(\d+)$", escalones, re.MULTILINE
    )[-1]
    if (
        "global_oom" not in kernel
        or not anon
        or not re.search(rf"^salida pid={pid} senal=9\b", escalones, re.MULTILINE)
        or leer("codigo-salida.txt").strip() != "137"
        or int(eventos[1]) - int(eventos[0]) != 1
        or arranques[0] != arranques[1]
        or int(solicitud) - int(completo) != 4
    ):
        raise ValueError(
            "La evidencia no confirma el OOM global del proceso de prueba."
        )
    filas = (
        ("Último escalón completo", f"{completo} MiB"),
        ("Escalón interrumpido (total solicitado)", f"{solicitud} MiB"),
        (
            "Memoria disponible tras el último escalón completo",
            f"{int(ram_completo) / 1024:.2f} MiB",
        ),
        (
            "Memoria disponible antes de la última solicitud",
            f"{int(ram) / 1024:.2f} MiB",
        ),
        ("RSS anónimo de la víctima según el kernel", f"{int(anon[1]) / 1024:.2f} MiB"),
        ("Contador OOM del kernel", f"{eventos[0]} → {eventos[1]}"),
        ("PID de la carga terminada", pid),
        ("Arranque conservado", "Sí"),
    )
    lineas = ["| Evidencia | Valor |", "|---|---|"]
    lineas.extend(f"| {campo} | {valor} |" for campo, valor in filas)
    print("\n".join(lineas))


if __name__ == "__main__":
    generar()
