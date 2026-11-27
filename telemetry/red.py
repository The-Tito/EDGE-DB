"""Mide desde la Mac el desfase del reloj de la Pi mediante SSH."""

import argparse
import csv
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", help="Alias SSH configurado para el enlace a medir")
    parser.add_argument(
        "--direccion",
        help="Dirección alternativa de la misma Pi, con ámbito IPv6 si aplica",
    )
    args = parser.parse_args()

    command = [
        "ssh",
        "-oBatchMode=yes",
        "-oConnectTimeout=5",
    ]
    if args.direccion:
        address = args.direccion.replace("%", "%%")
        command.extend(["-o", f"HostName={address}"])
    command.extend([args.host, "while read -r token; do date +%s.%N; done"])
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["envio_mac_ns", "pi_ns", "recepcion_mac_ns", "ida_vuelta_ns"])
    with subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as session:
        for _ in range(20):
            start = time.time_ns()
            monotonic_start = time.monotonic_ns()
            session.stdin.write(b"x\n")
            session.stdin.flush()
            reading = session.stdout.readline()
            end = time.time_ns()
            elapsed = time.monotonic_ns() - monotonic_start
            if not reading:
                raise SystemExit("Se cerró SSH antes de recibir la hora de la Pi.")
            if abs(end - start - elapsed) > 1_000_000:
                raise SystemExit("Cambió el reloj de la Mac durante la medición.")
            seconds, nanoseconds = reading.strip().split(b".")
            remote = int(seconds) * 10**9 + int(nanoseconds)
            writer.writerow([start, remote, end, elapsed])
            time.sleep(0.05)
        session.stdin.close()
        if session.wait(timeout=5):
            raise SystemExit("La sesión SSH terminó con error.")


if __name__ == "__main__":
    main()
