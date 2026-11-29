"""Genera las tablas y figuras del reporte a partir de las corridas físicas."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path
from statistics import median

import yaml

from runner.anexo_capacidad import leer as leer_capacidad
from runner.consolidar import CONFIG, consolidar
from runner.graficar import MOTORES, plt

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "results"
CRUDO = DATOS / "raw"
MATRIZ = CRUDO / "matriz/edge-a-20261127-v2"
VALIDACION = CRUDO / "validacion/dataset-edge-a-20261127"
EXCLUIDA = DATOS / "descartadas/edge-a-20261127"
DESTINO = Path(__file__).resolve().parent / "generados"


def leer_json(ruta):
    return json.loads(ruta.read_bytes())


def formato(valor, decimales=2):
    return f"{valor:.{decimales}f}".replace(".", ",")


def escribir(nombre, contenido):
    (DESTINO / f"{nombre}.tex").write_text(contenido + "\n", encoding="utf-8")


def fila(valores):
    return " & ".join(str(v) for v in valores) + r" \\"


def escribir_filas(nombre, filas):
    barra = chr(92)
    contenido = "\n".join(filas)
    escribir(
        nombre.lower(),
        f"{barra}newcommand{{{barra}Filas{nombre}}}{{%\n{contenido}%\n}}",
    )


def tablas(celdas):
    rendimiento = []
    recursos = []
    for consulta in ("q1", "q2"):
        for c in (celda for celda in celdas if celda["consulta"] == consulta):
            id_motor = c["motor"]
            comun = [
                MOTORES[id_motor][0],
                c["visitas"],
                consulta.upper(),
                c["clientes"],
            ]
            metricas = c["metricas"]
            rendimiento.append(
                fila(
                    [
                        *comun,
                        c["validas"],
                        f"{c['fallidas']}/{c['interrumpidas']}",
                        *(
                            formato(metricas[k]["mediana"])
                            + " / "
                            + formato(metricas[k]["iqr"])
                            for k in (
                                "throughput_qps",
                                "latency_p95_ms",
                                "latency_p99_ms",
                            )
                        ),
                    ]
                )
            )
            recursos.append(
                fila(
                    [
                        *comun,
                        formato(metricas["cpu_percent_mean"]["mediana"], 1),
                        formato(metricas["rss_max_mb"]["mediana"], 1),
                        formato(metricas["available_memory_min_mb"]["mediana"], 1),
                        formato(metricas["io_read_bytes"]["mediana"] / 1e6),
                        formato(metricas["io_write_bytes"]["mediana"] / 1e6),
                        formato(metricas["temperature_max_c"]["mediana"], 1),
                        formato(metricas["cpu_frequency_mean_mhz"]["mediana"], 0),
                    ]
                )
            )
    escribir_filas("Rendimiento", rendimiento)
    escribir_filas("Recursos", recursos)


def so():
    filas = []
    memorias = {}
    for nombre, carpeta in (
        ("DietPi 10.9.3", "dietpi"),
        ("Raspberry Pi OS Lite", "rpios"),
        ("Ubuntu Server 26.04.1", "ubuntu"),
    ):
        pruebas = sorted((CRUDO / "analisis/so" / carpeta).glob("*/muestras.csv"))
        if len(pruebas) != 3:
            raise ValueError(f"Faltan arranques para {nombre}.")
        valores = []
        cpu = []
        arranques = []
        for ruta in pruebas:
            with ruta.open() as f:
                muestras = list(csv.DictReader(f))
            valores.append(median(int(r["mem_disponible_kb"]) for r in muestras) / 1024)
            diferencias = {
                k: int(muestras[-1][k]) - int(muestras[0][k])
                for k in (
                    "cpu_user",
                    "cpu_nice",
                    "cpu_system",
                    "cpu_idle",
                    "cpu_iowait",
                    "cpu_irq",
                    "cpu_softirq",
                    "cpu_steal",
                )
            }
            total = sum(diferencias.values())
            cpu.append(
                100
                * (total - diferencias["cpu_idle"] - diferencias["cpu_iowait"])
                / total
            )
            estatico = ruta.with_name("estatico.txt").read_text()
            duracion = re.search(
                r"^Startup finished .* = (?:(\d+)min )?([\d.]+)s$",
                estatico,
                re.MULTILINE,
            )
            if not duracion:
                raise ValueError(f"Falta tiempo de arranque en {ruta}.")
            arranques.append(60 * int(duracion[1] or 0) + float(duracion[2]))
        memorias[carpeta] = median(valores)
        filas.append(
            fila(
                [
                    nombre,
                    *[formato(v, 1) for v in valores],
                    formato(median(cpu)),
                    formato(median(arranques), 1),
                ]
            )
        )
    escribir_filas("Sistemas", filas)
    return memorias


def serie_temporal(celdas):
    seleccion = []
    fig, ejes = plt.subplots(
        2, 2, figsize=(10, 5.2), sharex="col", layout="constrained"
    )
    for col, consulta in enumerate(("q1", "q2")):
        for motor, (nombre, color) in MOTORES.items():
            celda = next(
                c
                for c in celdas
                if (c["motor"], c["visitas"], c["consulta"], c["clientes"])
                == (motor, 50000, consulta, 5)
            )
            carpeta = MATRIZ / motor / "visitas-50000" / consulta
            with (carpeta / "matriz.csv").open() as f:
                filas = [
                    r
                    for r in csv.DictReader(f)
                    if r["concurrency"] == "5" and r["status"] == "completed"
                ]
            qps = celda["metricas"]["throughput_qps"]["mediana"]
            muestra = min(
                filas,
                key=lambda r: (abs(float(r["throughput_qps"]) - qps), r["run_id"]),
            )
            seleccion.append(
                fila([nombre, consulta.upper(), f"\\texttt{{{muestra['run_id']}}}"])
            )
            ruta = carpeta / muestra["run_id"]
            intervalo = leer_json(ruta / "meta.json")["intervalo_telemetria"]
            inicio = intervalo["inicio_medido_uptime_pi_s"]
            fin = intervalo["fin_medido_uptime_pi_s"]
            with (ruta / "telemetria.csv").open() as f:
                datos = [
                    r
                    for r in csv.DictReader(f)
                    if inicio <= float(r["uptime_s"]) <= fin
                ]
            tiempo = [float(r["uptime_s"]) - inicio for r in datos]
            for fila_indice, campo, divisor in (
                (0, "temp_mC", 1000),
                (1, "arm_Hz", 1e6),
            ):
                ejes[fila_indice, col].plot(
                    tiempo,
                    [int(r[campo]) / divisor for r in datos],
                    color=color,
                    label=nombre,
                    lw=1.2,
                )
        ejes[0, col].set_title(consulta.upper())
        ejes[1, col].set_xlabel("Tiempo desde el inicio de la medición (s)")
    ejes[0, 0].set_ylabel("Temperatura del SoC (°C)")
    ejes[1, 0].set_ylabel("Frecuencia ARM (MHz)")
    for eje in ejes[1]:
        eje.ticklabel_format(axis="y", useOffset=False, style="plain")
    # Misma escala en ambas consultas: las variaciones de milésimas de MHz no
    # deben verse como caídas de frecuencia.
    ejes[1, 1].set_ylim(ejes[1, 0].get_ylim())
    ejes[0, 0].legend()
    for eje in ejes.flat:
        eje.grid(alpha=0.2)
    escribir_filas("Trazas", seleccion)
    fig.savefig(DESTINO / "termica-tiempo.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def distribuciones(celdas):
    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.35), layout="constrained")
    conteos = []
    for eje, consulta in zip(ejes, ("q1", "q2"), strict=True):
        for motor, (nombre, color) in MOTORES.items():
            celda = next(
                c
                for c in celdas
                if (c["motor"], c["visitas"], c["consulta"], c["clientes"])
                == (motor, 50000, consulta, 5)
            )
            latencias = []
            for intento in celda["intentos"]:
                if intento["status"] != "completed":
                    continue
                ruta = MATRIZ / motor / "visitas-50000" / consulta / intento["run_id"]
                for archivo in ruta.glob("latencias-*.csv"):
                    with archivo.open() as f:
                        latencias.extend(
                            int(r["latencia_ns"]) / 1e6 for r in csv.DictReader(f)
                        )
            if len(latencias) != sum(
                i["respuestas"] for i in celda["intentos"] if i["status"] == "completed"
            ):
                raise ValueError(f"Trazas incompletas en {motor} {consulta}.")
            conteos.append(
                fila([nombre, consulta.upper(), len(latencias), celda["validas"]])
            )
            latencias.sort()
            percentil = [100 * i / len(latencias) for i in range(1, len(latencias) + 1)]
            eje.step(
                latencias, percentil, where="post", color=color, label=nombre, lw=1.25
            )
        eje.set_title(consulta.upper())
        eje.set_xlabel("Latencia por consulta (ms, escala logarítmica)")
        eje.set_xscale("log")
        eje.set_ylim(0, 101)
        eje.axhline(95, color="0.65", ls="--", lw=0.8)
        eje.grid(alpha=0.2)
    ejes[0].set_ylabel("Consultas acumuladas (%)")
    ejes[0].legend(loc="lower right")
    escribir_filas("Cobertura", conteos)
    fig.savefig(DESTINO / "distribucion-latencia.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def escalamiento(celdas):
    fig, ejes = plt.subplots(2, 2, figsize=(9.6, 5.2), layout="constrained")
    for columna, consulta in enumerate(("q1", "q2")):
        latencia, rendimiento = ejes[:, columna]
        for motor, (nombre, color) in MOTORES.items():
            casos = [
                c for c in celdas if (c["motor"], c["consulta"]) == (motor, consulta)
            ]
            volumen = sorted(
                (c for c in casos if c["clientes"] == 1), key=lambda c: c["visitas"]
            )
            clientes = sorted(
                (c for c in casos if c["visitas"] == 50000), key=lambda c: c["clientes"]
            )
            for percentil, estilo in (("p95", "-"), ("p99", "--")):
                latencia.plot(
                    [c["visitas"] for c in volumen],
                    [
                        c["metricas"][f"latency_{percentil}_ms"]["mediana"]
                        for c in volumen
                    ],
                    marker="o" if percentil == "p95" else "x",
                    linestyle=estilo,
                    color=color,
                    label=f"{nombre} {percentil.upper()}",
                )
            rendimiento.plot(
                [c["clientes"] for c in clientes],
                [c["metricas"]["throughput_qps"]["mediana"] for c in clientes],
                marker="o",
                color=color,
                label=nombre,
            )
        latencia.set_title(consulta.upper())
        latencia.set_xticks([1000, 50000], ["1 000", "50 000"])
        latencia.set_yscale("log")
        latencia.set_xlabel("Visitas con un cliente")
        rendimiento.set_xticks([1, 2, 5])
        rendimiento.set_xlabel("Clientes con 50 000 visitas")
    ejes[0, 0].set_ylabel("Latencia (ms, escala logarítmica)")
    ejes[1, 0].set_ylabel("Consultas por segundo")
    ejes[0, 0].legend(fontsize=8)
    ejes[1, 0].legend(fontsize=8)
    for eje in ejes.flat:
        eje.grid(alpha=0.23)
    fig.savefig(DESTINO / "escalamiento.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def nodos_postgres(nodo):
    yield nodo
    for hijo in nodo.get("Plans", []):
        yield from nodos_postgres(hijo)


def evidencia_planes():
    directorio = CRUDO / "validacion/dataset-edge-a-20261127/visitas-50000"
    mongo = leer_json(directorio / "mongo-resultados.json")["consultas"]
    postgres = leer_json(directorio / "postgres-resultados.json")["consultas"]
    grupo = next(e for e in mongo["q1"]["plan"]["stages"] if "$group" in e)
    cursor = next(e["$cursor"] for e in mongo["q2"]["plan"]["stages"] if "$cursor" in e)
    plan_qdos = cursor["executionStats"]["executionStages"]
    while plan_qdos["stage"] != "SORT":
        plan_qdos = plan_qdos["inputStage"]
    cifras = {
        "GruposQuno": str(grupo["nReturned"]),
        "MongoQunoDisco": "sí" if grupo["usedDisk"] else "no",
        "CandidatasQdos": str(cursor["executionStats"]["totalDocsExamined"]),
        "MongoQdosDisco": "sí" if plan_qdos["usedDisk"] else "no",
    }
    for consulta, sufijo in (("q1", "Uno"), ("q2", "Dos")):
        raiz = postgres[consulta]["plan"][0]["Plan"]
        orden = next(n for n in nodos_postgres(raiz) if n["Node Type"] == "Sort")
        cifras[f"PGOrden{sufijo}"] = orden["Sort Method"]
        cifras[f"PGEspacio{sufijo}"] = str(orden["Sort Space Used"])
        cifras[f"PGTemporales{sufijo}"] = str(raiz["Temp Written Blocks"])
    return cifras


def cargas():
    """Ocupación tras sincronizar, medida en la validación con los mismos subconjuntos (D-51)."""
    filas = []
    totales = {}
    for ruta in sorted((MATRIZ / "recibos").glob("*.json")):
        dato = leer_json(ruta)
        motor = dato.get("motor")
        if motor not in MOTORES:
            continue
        visitas = dato["documentos"]
        carga = leer_json(VALIDACION / f"visitas-{visitas}/{motor}-carga.json")
        if carga["dataset_sha256"] != dato["dataset_sha256"]:
            raise ValueError(
                f"El subconjunto de {ruta.name} no coincide con la validación."
            )
        espacio = leer_json(VALIDACION / f"{motor}-espacio.json")["visitas"][
            str(visitas)
        ]
        totales[motor, visitas] = espacio["total_bytes"]
        filas.append(
            fila(
                [
                    MOTORES[motor][0],
                    visitas,
                    *(
                        formato(espacio[k] / 1e6, 3)
                        for k in ("datos_bytes", "indices_bytes", "total_bytes")
                    ),
                ]
            )
        )
    if len(filas) != 4:
        raise ValueError("Se esperan cuatro recibos en la matriz.")
    escribir_filas("Cargas", filas)
    mayor = max(v for _, v in totales)
    return {
        "OcupacionRelacion": formato(
            totales["postgres", mayor] / totales["mongo", mayor], 1
        )
    }


def capacidad():
    """Cifras del extra de capacidad citadas en el texto del reporte."""
    grupos = leer_capacidad()
    cifras = {}
    for motor, prefijo in (("mongo", "Mongo"), ("postgres", "PG")):
        for consulta, sufijo in (("q1", "Uno"), ("q2", "Dos")):
            estados = {}
            for (m, q, _, visitas, clientes), grupo in grupos.items():
                if (m, q, clientes) == (motor, consulta, 1):
                    estados.setdefault(visitas, []).extend(x["status"] for x in grupo)
            completas = [v for v, e in estados.items() if "completed" in e]
            sin_validas = [v for v, e in estados.items() if "completed" not in e]
            cifras[f"CapMax{prefijo}{sufijo}"] = f"{max(completas):,}".replace(
                ",", r"\,"
            )
            en_tope = estados[max(completas)]
            cifras[f"CapMaxVI{prefijo}{sufijo}"] = (
                f"{en_tope.count('completed')} de {len(en_tope)}"
            )
            primera = [v for v in sin_validas if v > max(completas)]
            cifras[f"CapFallo{prefijo}{sufijo}"] = (
                f"{min(primera):,}".replace(",", r"\,") if primera else "—"
            )
    serie = {
        clientes: [x["metricas"] for x in grupo if x["status"] == "completed"]
        for (m, q, bloque, visitas, clientes), grupo in grupos.items()
        if (m, q, bloque, visitas) == ("mongo", "q2", "concurrencia", 50000)
    }
    tope = max(c for c, v in serie.items() if v)
    for clientes, nombre in ((5, "Cinco"), (6, "Seis"), (tope, "Tope")):
        for campo, clave in (("throughput_qps", "QPS"), ("latency_p95_ms", "P")):
            cifras[f"CapMongoDos{nombre}{clave}"] = formato(
                median(x[campo] for x in serie[clientes])
            )
    cifras["CapMongoDosTopeClientes"] = str(tope)
    seis_q1 = [
        x["status"]
        for (m, q, _, visitas, clientes), grupo in grupos.items()
        if (m, q, visitas, clientes) == ("mongo", "q1", 50000, 6)
        for x in grupo
    ]
    cifras["CapMongoUnoSeisValidas"] = str(seis_q1.count("completed"))
    cifras["CapMongoUnoSeisIntentos"] = str(len(seis_q1))
    presion = []
    for ruta in (CRUDO / "presion-memoria/edge-a-20261128").glob("c*/matriz.csv"):
        with ruta.open() as f:
            presion += [r for r in csv.DictReader(f) if r["status"] == "completed"]
    cifras["PresionVisitas"] = f"{int(presion[0]['document_count']):,}".replace(
        ",", r"\,"
    )
    cifras["PresionClientes"] = str(max(int(r["concurrency"]) for r in presion))
    meta = next((CRUDO / "presion-memoria/edge-a-20261128").glob("c*/*/meta.json"))
    cifras["PresionPlazo"] = str(
        leer_json(meta)["config"]["corrida"]["timeout_consulta_s"]
    )
    p95 = {}
    for visitas, nombre in ((50000, "Cincuenta"), (100000, "Cien")):
        validas = [
            x["metricas"]
            for (m, q, _, v, clientes), grupo in grupos.items()
            if (m, q, v, clientes) == ("postgres", "q2", visitas, 1)
            for x in grupo
            if x["status"] == "completed"
        ]
        p95[visitas] = median(x["latency_p95_ms"] for x in validas)
        cifras[f"CapPGDosP{nombre}"] = formato(p95[visitas])
        cifras[f"CapPGDosCPU{nombre}"] = formato(
            median(x["cpu_percent_mean"] for x in validas), 1
        )
        cifras[f"CapPGDosRAM{nombre}"] = formato(
            min(x["available_memory_min_mb"] for x in validas), 0
        )
        cifras[f"CapPGDosLectura{nombre}"] = formato(
            max(x["io_read_bytes"] for x in validas) / 1e6
        )
        cifras[f"CapPGDosEscritura{nombre}"] = formato(
            max(x["io_write_bytes"] for x in validas) / 1e6
        )
    nucleos = [n for n in nucleos_pg_dos(100000)]
    cifras["CapPGDosNucleoCien"] = formato(min(n[0] for n in nucleos), 1)
    cifras["CapPGDosRestoCien"] = formato(max(max(n[1:]) for n in nucleos), 1)
    cifras["CapPGDosRazon"] = formato(p95[100000] / p95[50000], 1)
    return cifras


def nucleos_pg_dos(visitas):
    """CPU media por núcleo, de mayor a menor, en la ventana de PostgreSQL Q2 con un cliente."""
    resultado = []
    base = CRUDO / "capacidad/edge-a-20261127"
    for ruta in base.glob(f"*/postgres/visitas-{visitas}/q2/c1/*/*/meta.json"):
        meta = leer_json(ruta)
        if meta["status"] != "completed":
            continue
        tramo = meta["intervalo_telemetria"]
        with (ruta.parent / "telemetria.csv").open() as f:
            filas = [
                r
                for r in csv.DictReader(f)
                if tramo["primera_muestra_uptime_pi_s"]
                <= float(r["uptime_s"])
                <= tramo["ultima_muestra_uptime_pi_s"]
            ][1:]
        medias = [
            sum(float(r[f"cpu{i}_pct"]) for r in filas) / len(filas) for i in range(4)
        ]
        resultado.append(sorted(medias, reverse=True))
    if not resultado:
        raise ValueError("Faltan corridas válidas de PostgreSQL Q2 en capacidad.")
    return resultado


def comparar_excluida():
    """Compara la campaña excluida con la matriz final en las celdas comunes."""
    cifras = {}
    medianas = {}
    for consulta, sufijo in (("q1", "Uno"), ("q2", "Dos")):
        for raiz, prefijo in ((EXCLUIDA, "Excl"), (MATRIZ, "Final")):
            ruta = raiz / f"mongo/visitas-1000/{consulta}/matriz.csv"
            with ruta.open() as f:
                filas = [
                    float(r["latency_p95_ms"])
                    for r in csv.DictReader(f)
                    if r["status"] == "completed" and r["concurrency"] == "1"
                ]
            cifras[f"{prefijo}MongoP{sufijo}"] = formato(median(filas))
            cifras[f"{prefijo}MongoN{sufijo}"] = str(len(filas))
            medianas[prefijo, consulta] = median(filas)
        cifras[f"ExclDif{sufijo}"] = formato(
            100 * (medianas["Excl", consulta] / medianas["Final", consulta] - 1), 1
        )
        ruta = MATRIZ / f"postgres/visitas-1000/{consulta}/matriz.csv"
        with ruta.open() as f:
            pg = median(
                float(r["latency_p95_ms"])
                for r in csv.DictReader(f)
                if r["status"] == "completed" and r["concurrency"] == "1"
            )
        cifras[f"MotoresDif{sufijo}"] = formato(
            100 * (medianas["Final", consulta] / pg - 1), 0
        )
    return cifras


def firmware():
    """Cuenta las corridas válidas de la matriz sin indicadores de firmware."""
    filas = []
    for ruta in MATRIZ.glob("*/*/*/matriz.csv"):
        with ruta.open() as f:
            filas += [r for r in csv.DictReader(f) if r["status"] == "completed"]
    return {
        "FirmwareCero": str(sum(r["throttling_flags"] == "0x0" for r in filas)),
        "FirmwareTotal": str(len(filas)),
    }


def main():
    DESTINO.mkdir(exist_ok=True)
    plan = yaml.safe_load((RAIZ / CONFIG).read_bytes())
    celdas = consolidar(MATRIZ, plan)
    if not celdas or any(c["esperadas"] != c["validas"] for c in celdas):
        raise ValueError("El informe requiere la matriz completa.")
    tablas(celdas)
    ocupacion = cargas()
    memorias = so()
    serie_temporal(celdas)
    distribuciones(celdas)
    escalamiento(celdas)
    hw = leer_json(RAIZ / "hardware/edge-a.json")
    inicial = (
        CRUDO / "oom-mongodb-verificado/edge-a-20261128/kernel-recuperado.log"
    ).read_text()
    marcas = [
        Decimal(l.split("]")[0].removeprefix("[").strip())
        for l in inicial.splitlines()
        if "EDGE-MVER v50000 c2" in l or "Killed process 15339 (mongod)" in l
    ]
    segundos = round(marcas[1] - marcas[0])
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    excluida = RAIZ / "results/descartadas/edge-a-20261127"
    descartes = [leer_json(p)["status"] for p in excluida.rglob("meta.json")]
    referencia = CRUDO / "validacion/dataset-edge-a-20261127"
    valores = {
        "ExcluidasValidas": str(descartes.count("completed")),
        "ExcluidasInterrumpidas": str(descartes.count("interrupted")),
        "QDosPequena": str(
            leer_json(referencia / "visitas-1000/comparacion.json")["coincidencias"][
                "q2"
            ]["filas"]
        ),
        "QDosGrande": str(
            leer_json(referencia / "visitas-50000/comparacion.json")["coincidencias"][
                "q2"
            ]["filas"]
        ),
        "Celdas": str(len(celdas)),
        "Validas": str(sum(c["validas"] for c in celdas)),
        "RAMUtil": formato(hw["memoria"]["total_kib"] / 1024, 1),
        "MicroSD": formato(hw["microsd"]["bytes_detectados"] / 1e9, 2),
        "BrechaSO": formato(memorias["dietpi"] - memorias["rpios"], 0),
        "DemoraMongo": f"{horas} h {minutos} min {segundos} s",
    }
    for c in celdas:
        if c["visitas"] == 50000 and c["clientes"] == 5:
            prefijo = ("Mongo" if c["motor"] == "mongo" else "PG") + (
                "Uno" if c["consulta"] == "q1" else "Dos"
            )
            for comando, campo in (
                ("QPS", "throughput_qps"),
                ("Pnoventa", "latency_p95_ms"),
                ("CPU", "cpu_percent_mean"),
                ("Escritura", "io_write_bytes"),
            ):
                valor = c["metricas"][campo]["mediana"]
                valores[prefijo + comando] = formato(
                    valor / 1e6 if comando == "Escritura" else valor
                )
    sintetico = (CRUDO / "oom-sintetico/edge-a-20261128/escalones.log").read_text()
    for clave, evento in (("OOMUltimo", "completo"), ("OOMSolicitado", "solicitud")):
        valores[clave] = re.findall(rf"^{evento} mib=(\d+) ", sintetico, re.MULTILINE)[
            -1
        ]
    valores.update(evidencia_planes())
    valores.update(capacidad())
    valores.update(firmware())
    valores.update(ocupacion)
    valores.update(comparar_excluida())
    valores["PlazoConsulta"] = str(plan["corrida"]["timeout_consulta_s"])
    for c in celdas:
        if (c["motor"], c["visitas"], c["consulta"]) == ("postgres", 50000, "q1"):
            nombre = {1: "Uno", 2: "Dos", 5: "Cinco"}[c["clientes"]]
            valores[f"PGUnoEscrituraC{nombre}"] = formato(
                c["metricas"]["io_write_bytes"]["mediana"] / 1e6
            )
    barra = chr(92)
    definiciones = [
        f"{barra}newcommand{{{barra}{k}}}{{{v}}}" for k, v in valores.items()
    ]
    escribir("cifras", "\n".join(definiciones))


if __name__ == "__main__":
    main()
