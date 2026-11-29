"""Coordina clientes independientes y vigila la telemetría durante la carga."""

import csv
import math
import multiprocessing
import subprocess
import time
from contextlib import ExitStack
from datetime import UTC, datetime

from runner import telemetria
from runner.minimo import medir_rendimiento, preparar_consulta
from workloads.verificar import canonizar


class Interrupcion(RuntimeError):
    """La corrida debe detenerse y puede reintentarse al resolver la causa."""


def perdida_conexion(error):
    from psycopg import OperationalError
    from pymongo.errors import ConnectionFailure

    return isinstance(error, ConnectionFailure) or (
        isinstance(error, OperationalError)
        and (not error.sqlstate or error.sqlstate.startswith("08"))
    )


def esperar_inicio(evento, padre):
    while not evento.wait(0.2):
        if not padre.is_alive():
            return False
    return padre.is_alive()


def cliente(
    carga, consulta, fases, referencia, carpeta, numero, reloj, calentar, medir, eventos
):
    padre = multiprocessing.parent_process()
    try:
        with preparar_consulta(carga, consulta, fases["timeout_consulta_s"]) as (
            version,
            ejecutar,
        ):
            eventos.send(("listo", version))
            if not esperar_inicio(calentar, padre):
                return
            with (carpeta / f"warmup-{numero}.csv").open(
                "w", newline="", encoding="utf-8"
            ) as archivo:
                escritor = csv.writer(archivo, lineterminator="\n")
                escritor.writerow(
                    ("cliente", "consulta_n", "latencia_ns", "fin_monotonic_mac_ns")
                )
                filas_referencia = None
                consultas = 0
                while padre.is_alive() and (
                    not consultas or time.monotonic_ns() < reloj[0]
                ):
                    comienzo = time.monotonic_ns()
                    filas = ejecutar()
                    fin = time.monotonic_ns()
                    if filas_referencia is None:
                        canon = canonizar(consulta, filas, None)
                        if any(
                            canon[campo] != referencia[campo]
                            for campo in ("filas", "sha256")
                        ):
                            raise ValueError(
                                "El warm-up difiere de la referencia de 4.5."
                            )
                        filas_referencia = filas
                    elif filas != filas_referencia:
                        raise ValueError(
                            "Una respuesta del warm-up difiere de la referencia."
                        )
                    consultas += 1
                    escritor.writerow((numero, consultas, fin - comienzo, fin))
                    archivo.flush()
            with (carpeta / f"latencias-{numero}.csv").open(
                "w", newline="", encoding="utf-8"
            ) as archivo:
                escritor = csv.writer(archivo, lineterminator="\n")
                escritor.writerow(
                    ("cliente", "consulta_n", "latencia_ns", "fin_monotonic_mac_ns")
                )
                archivo.flush()
                eventos.send(("caliente", None))
                if not esperar_inicio(medir, padre):
                    return
                limite = reloj[1]
                consultas = 0
                while padre.is_alive() and (inicio := time.monotonic_ns()) < limite:
                    filas = ejecutar()
                    fin = time.monotonic_ns()
                    if filas != filas_referencia:
                        raise ValueError(
                            "Una respuesta medida difiere del warm-up validado."
                        )
                    consultas += 1
                    escritor.writerow((numero, consultas, fin - inicio, fin))
                    archivo.flush()
            eventos.send(("completo", None))
    except Exception as error:  # noqa: BLE001 - comunicar el fallo al coordinador
        clase = "interrupted" if perdida_conexion(error) else "failed"
        eventos.send((clase, type(error).__name__))
    finally:
        eventos.close()


class Vigilancia:
    def __init__(self, archivo, proceso, inicial, fases, meta):
        self.archivo = archivo
        self.proceso = proceso
        self.inicial = inicial
        self.fases = fases
        self.meta = meta
        self.cabecera = None
        self.ultima = time.monotonic()

    def comprobar(self):
        while True:
            posicion = self.archivo.tell()
            linea = self.archivo.readline()
            if not linea.endswith("\n"):
                self.archivo.seek(posicion)
                break
            fila = next(csv.reader([linea]))
            if self.cabecera is None:
                self.cabecera = fila
                continue
            datos = dict(zip(self.cabecera, fila, strict=True))
            self.ultima = time.monotonic()
            self.meta["ultima_muestra"] = datos
            if int(datos["oom_kill"]) > self.inicial["oom_kill"]:
                raise Interrupcion("OOM detectado durante el muestreo.")
            if float(datos["temp_mC"]) >= 1000 * self.fases["temperatura_parada_c"]:
                raise Interrupcion("Se alcanzó el umbral de temperatura.")
            flags = int(datos["throttled"], 16)
            historicos_nuevos = flags & ~int(self.inicial["throttled"], 16) & 0xF0000
            if flags & 0xF or historicos_nuevos:
                raise Interrupcion("Aviso de voltaje, frecuencia o temperatura.")
            if not datos["engine_rss_kib"]:
                raise Interrupcion("El muestreador dejó de detectar el motor.")
        if self.proceso.poll() is not None:
            raise Interrupcion("Terminó el canal SSH de telemetría durante la corrida.")
        if time.monotonic() - self.ultima > self.fases["silencio_telemetria_s"]:
            raise Interrupcion("La telemetría dejó de llegar por SSH.")


def esperar(eventos, fase, plazo, vigilancia=None):
    pendientes = set(eventos)
    recibidos = []
    while pendientes:
        if vigilancia:
            vigilancia.comprobar()
        for canal in tuple(pendientes):
            if not canal.poll():
                continue
            try:
                estado, valor = canal.recv()
            except EOFError as error:
                raise Interrupcion("Terminó un cliente sin cerrar su fase.") from error
            if estado == "interrupted":
                raise Interrupcion(f"Se perdió la conexión de un cliente ({valor}).")
            if estado != fase:
                raise ValueError(f"Un cliente falló durante {fase} ({valor}).")
            recibidos.append(valor)
            pendientes.remove(canal)
        if time.monotonic() > plazo:
            raise Interrupcion(f"Se agotó el plazo de la fase {fase}.")
        if pendientes:
            time.sleep(0.025)
    return recibidos


def detener(proceso):
    proceso.join(timeout=0.1)
    if proceso.is_alive():
        proceso.terminate()
        proceso.join(timeout=1)
    if proceso.is_alive():
        proceso.kill()
        proceso.join()
    proceso.close()


def esperar_banda(host, dispositivo, fases, meta):
    observaciones = []
    consecutivas = 0
    comienzo = time.monotonic()
    while True:
        inicial = telemetria.estado(host)
        if (
            inicial["hostname"] != dispositivo["id"]
            or inicial["arquitectura"] != "aarch64"
        ):
            raise ValueError("El dispositivo no coincide con la configuración.")
        if (
            int(inicial["throttled"], 16) & 0xF
            or inicial["temp_mC"] >= 1000 * fases["temperatura_parada_c"]
        ):
            raise Interrupcion(
                "La Pi está fuera de la condición inicial de voltaje o temperatura."
            )
        banda = fases.get("inicio_termico")
        if banda is None:
            return inicial
        transcurrido = time.monotonic() - comienzo
        observaciones.append({"s": transcurrido, "temp_mC": inicial["temp_mC"]})
        meta["espera_termica"] = observaciones
        if inicial["temp_mC"] <= banda["max_c"] * 1000:
            consecutivas += 1
            if consecutivas >= banda["muestras"]:
                return inicial
        else:
            consecutivas = 0
        if transcurrido >= banda["max_espera_s"]:
            raise Interrupcion(
                "La Pi no volvió a la banda térmica inicial dentro del plazo."
            )
        time.sleep(1)


def correr(carga, consulta, config, cantidad, referencia, carpeta, meta):
    host = config["dispositivo"]["host_ssh"]
    fases = config["corrida"]
    timeout = fases["timeout_consulta_s"]
    inicial = esperar_banda(host, config["dispositivo"], fases, meta)
    meta["estado_inicial"] = inicial
    meta["red_reloj"] = telemetria.reloj(host, carpeta / "reloj.csv")
    contexto = multiprocessing.get_context("spawn")
    reloj = contexto.Array("q", 2)
    calentar, medir = contexto.Event(), contexto.Event()
    canales = []
    try:
        with ExitStack() as recursos:
            for numero in range(1, cantidad + 1):
                receptor, emisor = contexto.Pipe(duplex=False)
                recursos.callback(receptor.close)
                proceso = contexto.Process(
                    target=cliente,
                    args=(
                        carga,
                        consulta,
                        fases,
                        referencia,
                        carpeta,
                        numero,
                        reloj,
                        calentar,
                        medir,
                        emisor,
                    ),
                )
                with emisor:
                    proceso.start()
                recursos.callback(detener, proceso)
                canales.append(receptor)
            versiones = esperar(canales, "listo", time.monotonic() + 2 * timeout + 5)
            if len(set(versiones)) != 1:
                raise ValueError(
                    "Los clientes encontraron versiones distintas del motor."
                )
            meta["engine_version"] = versiones[0]
            version_esperada = config.get("version_motor")
            if version_esperada is not None and versiones[0] != version_esperada:
                raise ValueError(
                    f"Versión del motor: {versiones[0]}. Se esperaba {version_esperada}."
                )
            ancla = telemetria.ancla_uptime(host)
            meta["ancla_inicial"] = ancla
            duracion = sum(
                fases[campo] for campo in ("warmup_s", "medicion_s", "cooldown_s")
            )
            muestreador = recursos.enter_context(
                telemetria.transmitir(
                    host,
                    duracion + 2 * timeout + 10,
                    carga["motor"],
                    carpeta,
                    costo=fases.get("medir_costo_muestreador", False),
                )
            )
            archivo = recursos.enter_context(
                (carpeta / "telemetria.csv").open(encoding="utf-8")
            )
            vigilancia = Vigilancia(archivo, muestreador, inicial, fases, meta)
            margen = time.monotonic() + fases["silencio_telemetria_s"] + 2
            while "ultima_muestra" not in meta:
                vigilancia.comprobar()
                if time.monotonic() > margen:
                    raise Interrupcion("No llegó la primera muestra.")
                time.sleep(0.05)
            meta["inicio_warmup_monotonic_mac_ns"] = time.monotonic_ns()
            reloj[0] = meta["inicio_warmup_monotonic_mac_ns"] + int(
                fases["warmup_s"] * 1e9
            )
            calentar.set()
            esperar(canales, "caliente", reloj[0] / 1e9 + timeout + 2, vigilancia)
            meta["timestamp_start"] = datetime.now(UTC).isoformat(
                timespec="milliseconds"
            )
            inicio = time.monotonic_ns()
            reloj[1] = inicio + int(fases["medicion_s"] * 1e9)
            meta["inicio_monotonic_mac_ns"] = inicio
            medir.set()
            esperar(canales, "completo", reloj[1] / 1e9 + timeout + 2, vigilancia)
            meta["inicio_cooldown_monotonic_mac_ns"] = time.monotonic_ns()
            hasta = time.monotonic() + fases["cooldown_s"]
            while time.monotonic() < hasta:
                vigilancia.comprobar()
                time.sleep(0.05)
            vigilancia.comprobar()
            meta["fin_cooldown_monotonic_mac_ns"] = time.monotonic_ns()
    finally:
        try:
            meta["estado_final"] = telemetria.estado(host)
        except (subprocess.SubprocessError, OSError, ValueError):
            pass
    if "estado_final" not in meta:
        raise Interrupcion("No se pudo comprobar el estado final de la Pi.")
    final = meta["estado_final"]
    if (
        final["boot_id"] != inicial["boot_id"]
        or final["oom_kill"] != inicial["oom_kill"]
    ):
        raise Interrupcion("Cambió el arranque o el contador OOM de la Pi.")
    flags = int(final["throttled"], 16)
    if flags & 0xF or flags & ~int(inicial["throttled"], 16) & 0xF0000:
        raise Interrupcion(
            "Se detectó un aviso de voltaje, frecuencia o temperatura al terminar."
        )
    latencias = []
    fin = reloj[1]
    por_cliente = []
    for numero in range(1, cantidad + 1):
        with (carpeta / f"latencias-{numero}.csv").open(
            encoding="utf-8", newline=""
        ) as archivo:
            respuestas = list(csv.DictReader(archivo))
        if not respuestas:
            raise ValueError(f"El cliente {numero} quedó sin respuestas medidas.")
        por_cliente.append(len(respuestas))
        for respuesta in respuestas:
            latencias.append(int(respuesta["latencia_ns"]))
            fin = max(fin, int(respuesta["fin_monotonic_mac_ns"]))
    meta["ancla_final"] = telemetria.ancla_uptime(host)
    # Dejar constancia de la ventana y el trabajo efectivo de cada cliente.
    duracion = (fin - inicio) / 1e9
    assert math.isfinite(duracion) and duracion > 0
    meta.update(
        fin_monotonic_mac_ns=fin,
        duracion_medida_s=duracion,
        consultas_completas=len(latencias),
        respuestas_por_cliente=por_cliente,
    )
    resumen, intervalo = telemetria.resumir(
        carpeta / "telemetria.csv",
        (ancla, meta["ancla_final"]),
        inicio / 1e9,
        fin / 1e9,
    )
    meta["intervalo_telemetria"] = intervalo
    return {**medir_rendimiento(latencias, duracion), **resumen}
