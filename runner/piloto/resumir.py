"""Agrupa celdas del piloto y calcula el costo directo del muestreador."""

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median


def leer_csv(ruta):
    with ruta.open(newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def intervalo(meta, muestras):
    limites = meta["intervalo_telemetria"]
    return [
        fila
        for fila in muestras
        if limites["primera_muestra_uptime_pi_s"]
        <= float(fila["uptime_s"])
        <= limites["ultima_muestra_uptime_pi_s"]
    ]


def pendiente(filas):
    valores = [int(fila["latencia_ns"]) / 1e6 for fila in filas]
    if len(valores) < 4:
        return None
    mitad = len(valores) // 2
    return median(valores[mitad:]) / median(valores[:mitad])


def retorno_termico(meta, muestras):
    """Primera secuencia completa dentro de la banda después de acabar la carga."""
    limites = meta["intervalo_telemetria"]["desfase_uptime_menos_monotonic_s"]
    inicio = meta["inicio_cooldown_monotonic_mac_ns"] / 1e9 + max(limites)
    fin = meta["fin_cooldown_monotonic_mac_ns"] / 1e9 + min(limites)
    banda = meta["config"]["corrida"]["inicio_termico"]
    seguidas = 0
    for fila in muestras:
        uptime = float(fila["uptime_s"])
        if uptime < inicio:
            continue
        if uptime > fin:
            break
        if int(fila["temp_mC"]) <= banda["max_c"] * 1000:
            seguidas += 1
            if seguidas >= banda["muestras"]:
                return round(uptime - inicio, 3)
        else:
            seguidas = 0
    return None


def procesar(ruta):
    grupos = defaultdict(list)
    for archivo in sorted(ruta.glob("*/*/*/matriz.csv")):
        for fila in leer_csv(archivo):
            intento = archivo.parent / fila["run_id"]
            meta = json.loads((intento / "meta.json").read_bytes())
            clave = (
                fila["engine"],
                int(fila["document_count"]),
                fila["query_id"],
                int(fila["concurrency"]),
            )
            registro = {"run_id": fila["run_id"], "status": fila["status"]}
            if fila["status"] != "completed":
                grupos[clave].append({**registro, "causa": meta.get("causa")})
                continue
            muestras = leer_csv(intento / "telemetria.csv")
            medidas = intervalo(meta, muestras)
            primera, ultima = medidas[0], medidas[-1]
            cpu = (float(ultima["sampler_cpu_s"]) - float(primera["sampler_cpu_s"])) / (
                float(ultima["uptime_s"]) - float(primera["uptime_s"])
            )
            calentamiento = [
                lectura
                for ruta_csv in sorted(intento.glob("warmup-*.csv"))
                if (lectura := pendiente(leer_csv(ruta_csv))) is not None
            ]
            entrada = meta["estado_inicial"]["temp_mC"] / 1000
            salida = meta["estado_final"]["temp_mC"] / 1000
            tiempos = {
                "espera_inicio_s": meta["espera_termica"][-1]["s"],
                "retorno_termico_s": retorno_termico(meta, muestras),
                "calentamiento_real_s": (
                    meta["inicio_monotonic_mac_ns"]
                    - meta["inicio_warmup_monotonic_mac_ns"]
                )
                / 1e9,
                "medicion_real_s": meta["duracion_medida_s"],
                "enfriamiento_real_s": (
                    meta["fin_cooldown_monotonic_mac_ns"]
                    - meta["inicio_cooldown_monotonic_mac_ns"]
                )
                / 1e9,
                "hasta_medicion_s": (
                    datetime.fromisoformat(meta["timestamp_start"])
                    - datetime.fromisoformat(meta["creado"])
                ).total_seconds(),
            }
            registro.update(
                tiempos,
                eng_version=fila["engine_version"],
                consultas=meta["consultas_completas"],
                qps=float(fila["throughput_qps"]),
                p95_ms=float(fila["latency_p95_ms"]),
                p99_ms=float(fila["latency_p99_ms"]),
                razon_mediana_calentamiento=calentamiento,
                temperatura_inicio_c=entrada,
                temperatura_fin_c=salida,
                temperatura_max_c=float(fila["temperature_max_c"]),
                memoria_disponible_min_mb=float(fila["available_memory_min_mb"]),
                io_read_bytes=int(fila["io_read_bytes"]),
                io_write_bytes=int(fila["io_write_bytes"]),
                muestreador_cpu_pct_un_nucleo=cpu * 100,
                muestreador_rss_max_kib=max(
                    int(muestra["sampler_rss_kib"]) for muestra in medidas
                ),
                flags=fila["throttling_flags"],
                rebooted=int(fila["rebooted"]),
                oom_killed=int(fila["oom_killed"]),
            )
            grupos[clave].append(registro)

    return [
        {
            "motor": motor,
            "visitas": visitas,
            "consulta": consulta,
            "clientes": clientes,
            "intentos": intentos,
        }
        for (motor, visitas, consulta, clientes), intentos in sorted(grupos.items())
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ruta", type=Path)
    print(json.dumps(procesar(parser.parse_args().ruta), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
