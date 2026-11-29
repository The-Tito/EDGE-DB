# Runbook · Repetir el experimento en la Raspberry Pi Zero 2 W

Pasos para repetir la medición, desde grabar la microSD hasta regenerar el reporte. Reúne lo que se
ejecutó en la Raspberry A del 2026-11-26 al 2026-11-28 y remite a los scripts del repositorio.

> **Estado de verificación (D-57).** Cada paso cita la evidencia de su ejecución real en la Raspberry A.
> Los comandos y sus opciones se comprobaron en la Mac el 2026-11-28: existen los scripts, aceptan las
> opciones citadas, los bloques de shell tienen sintaxis válida, los enlaces y sus anclas existen y el
> corpus regenerado reproduce las huellas de los manifiestos. El runbook completo **no se volvió
> a ensayar en la placa**, porque desde esa fecha no hay acceso a ella. Los pasos marcados como
> **[sin script]** se hicieron a mano y no dejaron un registro de sus comandos; para ellos se da la forma
> compatible con la configuración registrada.

## Convenciones

- `mac$` es una terminal en la Mac, en la raíz del repositorio. `pi$` es una sesión SSH en la Pi.
- **Revisar** es el resultado esperado. Si no se cumple, no se avanza y se consulta la tabla
  [Si algo falla](#si-algo-falla).
- Los tiempos salen de los registros de las corridas. Cuando un paso no dejó registro de duración, se
  indica «sin registro».
- Nunca se suben al repositorio la llave SSH, las contraseñas de los motores ni `dataset/data/`
  (`.gitignore`, pre-commit con gitleaks).

## Material

| Pieza | Detalle | Inventario |
|---|---|---|
| Placa | Raspberry Pi Zero 2 W Rev 1.0 con la carcasa metálica disipadora cerrada | HW-01, HW-02 |
| microSD | ADATA microSDHC de 32 GB, A1 | HW-03 |
| Cable | USB-A a micro-USB **de datos**, conectado directo al puerto **USB** de la Pi, sin el cortacorriente HW-05 | HW-04 |
| Mac | Apple Silicon con Python 3.13, Tectonic, pre-commit y Raspberry Pi Imager 2.0.12 | `CLAUDE.md` §Entorno |
| Respaldo de red | Hotspot Wi-Fi de 2.4 GHz, solo para recuperar el enlace USB | D-31 |

El puerto **USB** de la Pi da datos y alimentación. **PWR IN** solo da alimentación y no sirve para
este montaje ([conexión](../telemetry/conexion.md)).

## Resumen de tiempos

| Fase | Duración registrada | Evidencia |
|---|---|---|
| 1. microSD y DietPi | Sin registro de la grabación ni del primer arranque | [Bitácora 2026-11-26](bitacora.md) |
| 2. Red USB y acceso | Sin registro | [Conexión](../telemetry/conexion.md) |
| 3. Línea base en reposo | 10 min (602 muestras) | [Fase 0](../telemetry/fase0.md) |
| 4. Montaje de MongoDB | Sin registro | [Instalación](../results/raw/matriz/edge-a-20261127-v2/mongo-instalacion.txt) |
| 5. Carga de 50 000 visitas | 7,6 s en MongoDB y 14,3 s en PostgreSQL, con verificación | [Recibos](../results/raw/matriz/edge-a-20261127-v2/recibos/) |
| 6. Matriz por motor | Unas 1 h 44 min por motor: 1 h 43 min entre el inicio de la primera y el de la última corrida, más los 48 s de esa corrida | [Matriz v2](../results/raw/matriz/edge-a-20261127-v2/) |
| 8. Regenerar el reporte | Minutos en la Mac, sin la Pi | [Reporte](../report/README.md) |

Por celda, las cinco repeticiones tomaron unos 4 min con 1 000 visitas, 5 min con Q2 de 50 000 visitas
y 27 min con Q1 de 50 000 visitas, desde el inicio de la primera hasta el final de la quinta. Las celdas de Q1 con 50 000 visitas dominan la campaña.
El plan estimaba de 3,5 a 4 h en total para los dos motores, con la preparación incluida
([etapa 6](../context/etapas/etapa-6.md)).

## Fase 0 · Preparar la Mac

1. **Dependencias de Python.**
   ```sh
   mac$ python3.13 -m venv .venv
   mac$ .venv/bin/pip install -r runner/requirements.txt -r runner/requirements-figuras.txt
   mac$ pre-commit install
   ```
   **Revisar:** `.venv/bin/python -m runner.final --help` muestra las opciones `--visitas`, `--consulta`,
   `--carga`, `--salida` y `--revisada`.

2. **Corpus.** Se genera en la Mac con la semilla fija; no se versiona.
   ```sh
   mac$ .venv/bin/python -m dataset.generador
   ```
   **Revisar:** existen `dataset/data/visitas-1000` y `dataset/data/visitas-50000`, y sus huellas
   coinciden con [`dataset/manifiestos/`](../dataset/manifiestos/) ([verificación](../dataset/README.md#verificación)).

3. **Artefactos de MongoDB.** Descargar los dos archivos de
   [`provision/mongo/artefactos.sha256`](../provision/mongo/artefactos.sha256) desde las fuentes de
   [`provision/mongo/README.md`](../provision/mongo/README.md).
   ```sh
   mac$ (cd <descargas> && shasum -a 256 -c <repo>/provision/mongo/artefactos.sha256)
   ```
   **Revisar:** los dos archivos dicen `OK`.

4. **Paquetes de PostgreSQL.** La Pi no tiene salida a Internet por USB. Obtener la lista de los 25
   paquetes de `postgresql-17` 17.12-0+deb13u1 con `apt-get --print-uris` y sus SHA-256 con
   `apt-cache show`, descargarlos en la Mac y guardarlos en una carpeta `debs/`
   ([procedimiento](../provision/postgres/README.md)).

## Fase 1 · Grabar la microSD y ajustar DietPi

1. **Imagen.** `DietPi_RPi234-ARMv8-Trixie.img.xz`, desde la URL de
   [`imagen.txt`](../results/raw/analisis/so/dietpi/imagen.txt).
   ```sh
   mac$ shasum -a 256 DietPi_RPi234-ARMv8-Trixie.img.xz
   ```
   **Revisar:** el hash coincide con el registrado o con el que publica DietPi. Si DietPi publicó una
   imagen nueva, anotar el nuevo hash: la versión final se fija en el paso 3.

2. **Grabar** con Raspberry Pi Imager. Antes del primer arranque, en `dietpi.txt` y `dietpi-wifi.txt`
   de la partición de arranque, configurar: hostname `edge-a`, usuario `edge` con la llave pública de
   `~/.ssh/edge_db`, zona `America/Mexico_City`, el Wi-Fi del hotspot y `AUTO_SETUP_SWAPFILE_SIZE=0`.
   Mantener la autoactualización inicial ([protocolo del SO](sistema-operativo.md#62-procedimiento-por-candidato)).

3. **Primer arranque**, con la Pi alimentada por el puerto USB y conectada al hotspot. Esperar a que
   DietPi termine su configuración inicial y se actualice a 10.9.3.
   ```sh
   pi$ cat /boot/dietpi/.version; uname -r; cat /proc/swaps; df -h /
   ```
   **Revisar:** DietPi 10.9.3, kernel `6.18.60+rpt-rpi-v8`, sin swap (solo el encabezado en
   `/proc/swaps`) y la raíz de unos 29 GB.
   **Trampa conocida:** el 2026-11-26 la raíz quedó en 933 MiB sin journal y el asistente se detuvo.
   Se resolvió reactivando `dietpi-fs_partition_resize.service` ([bitácora](bitacora.md), entrada
   «Recuperación del primer arranque de DietPi»).

4. **Ajustes de DietPi**, iguales a los de la línea base (D-41,
   [ajustes](sistema-operativo.md#8-ajustes-propuestos-para-dietpi-paso-15-a-03)).
   **Revisar:** el ahorro de energía del Wi-Fi está desactivado, `journald` escribe en
   `/run/log/journal`, `/var/log` está en tmpfs, los temporizadores de APT están enmascarados y la GPU
   tiene 16 MiB.

## Fase 2 · Red USB y acceso desde la Mac

1. **Modo periférico.** En el `config.txt` de la partición de arranque, agregar
   `dtoverlay=dwc2,dr_mode=peripheral`.
   Instalar y habilitar el servicio versionado:
   ```sh
   mac$ scp telemetry/edge-a-usb.service edge-a:/tmp/
   pi$  sudo install -m 644 /tmp/edge-a-usb.service /etc/systemd/system/
   pi$  sudo systemctl enable edge-a-usb.service && sudo reboot
   ```
   Las direcciones MAC del servicio son las de la Raspberry A. En otra placa, cambiarlas en
   [`edge-a-usb.service`](../telemetry/edge-a-usb.service) antes de instalarlo.
   **Revisar:** tras el reinicio, `pi$ ip -br link show usb0` dice `UP`, y en la Mac
   `networksetup -listallhardwareports` muestra el *RNDIS/Ethernet Gadget* (`en10` en la Mac del
   experimento).

2. **Alias SSH.** En `~/.ssh/config` de la Mac, crear dos bloques: `edge-a` (por el hotspot) y
   `edge-a-usb` (por la IPv6 de enlace local de `usb0`). Los dos usan el usuario `edge`, la llave
   `~/.ssh/edge_db` y el mismo `HostKeyAlias`.
   ```
   Host edge-a-usb
       HostName fe80::c89c:edff:fee1:68aa%en10
       User edge
       IdentityFile ~/.ssh/edge_db
       HostKeyAlias edge-a
   ```
   La dirección sale de `pi$ ip -6 addr show usb0 scope link` y el sufijo `%en10`, del nombre de la
   interfaz en la Mac ([acceso sin hotspot](../telemetry/conexion.md#acceso-operativo-sin-hotspot--d-43)).
   **Revisar:** `ssh edge-a-usb hostname` devuelve `edge-a` y `ssh edge-a-usb 'sudo -n id -u'`
   devuelve `0`.

3. **Apagar el Wi-Fi para medir.** Con el acceso USB comprobado, dejar `wlan0` abajo durante las
   mediciones y conservar su configuración para recuperar el enlace.

## Fase 3 · Inventario, reloj y línea base

1. **Inventario.**
   ```sh
   mac$ ssh edge-a-usb 'sudo -n bash -s -- --json' < hardware/inventario.sh > hardware/<placa>.json
   ```
   **Revisar:** el modelo, DietPi, el kernel, la RAM y la microSD coinciden con
   [`edge-a.json`](../hardware/edge-a.json). Si difieren, registrarlo antes de medir.

2. **RTT y reloj.**
   ```sh
   mac$ .venv/bin/python telemetry/red.py edge-a-usb
   ```
   **Revisar:** devuelve 20 filas. Por USB, el RTT medio fue de 0,88 ms
   ([conexión](../telemetry/conexion.md#prueba-sin-el-cortacorriente)).

3. **Línea base en reposo** (Fase 0 del playbook): 602 muestras a 1 Hz con
   [`muestreador.sh`](../telemetry/muestreador.sh) sobre tmpfs, según
   [Fase 0](../telemetry/fase0.md).
   **Revisar:** `python3 telemetry/resumir-fase0.py <muestras.csv>` reporta unos 600 s, `throttled=0x0`
   y ningún OOM.

## Fase 4 · Montar un motor (uno a la vez)

Nunca hay dos motores instalados o activos a la vez (regla 8). Se empieza por MongoDB, como en la
matriz.

### MongoDB 7.0.40

1. **Transferir e instalar** ([procedimiento](../provision/mongo/README.md)).
   ```sh
   mac$ ssh edge-a-usb 'mkdir -p /var/tmp/edge-mongo-transfer'
   mac$ scp <descargas>/* provision/mongo/* edge-a-usb:/var/tmp/edge-mongo-transfer/
   pi$  cd /var/tmp/edge-mongo-transfer && montaje=$(bash instalar.sh .) && echo "$montaje"
   ```
   `instalar.sh` imprime la ruta del montaje (`/var/tmp/edge-mongo-37.XXXXXXXX`). **Anotarla:** las
   fases 4 y 7 la usan como `$montaje`, y la variable se pierde al abrir otra sesión SSH. En una sesión
   nueva, volver a asignarla con `montaje=<ruta anotada>`.
   **Revisar:** la salida empieza con «Sin procesos, paquetes, servicios ni puertos de ensayo de
   MongoDB o PostgreSQL», los dos hashes dicen `OK` y `mongod --version` informa `7.0.40`
   ([registro de la matriz](../results/raw/matriz/edge-a-20261127-v2/mongo-instalacion.txt)).

2. **Iniciar el servidor [sin script].** Con la configuración versionada
   [`factibilidad.yaml`](../provision/mongo/factibilidad.yaml): solo `127.0.0.1:27018` y una caché de
   WiredTiger de 0,25 GiB. El comando es el de `iniciar()` en
   [`probar.sh`](../provision/mongo/probar.sh), lanzado en segundo plano para que siga activo:
   ```sh
   pi$ cd "$montaje" && LD_LIBRARY_PATH="$PWD/openssl11" setsid ./mongod --config "$PWD/factibilidad.yaml" \
         --dbpath "$PWD/db" --logpath "$PWD/mongod.log" --logappend </dev/null >/dev/null 2>&1 &
   ```
   **Revisar:** `pi$ ss -ltn` muestra `127.0.0.1:27018`, y el preflight de la matriz dio
   `throttled=0x0` y unos 400 MB disponibles
   ([preflight](../results/raw/matriz/edge-a-20261127-v2/mongo-preflight.txt)).

3. **Túnel desde la Mac**, en una terminal aparte que queda abierta:
   ```sh
   mac$ ssh -NT -L 127.0.0.1:37018:127.0.0.1:27018 edge-a-usb
   mac$ export EDGE_MONGO_URI='mongodb://127.0.0.1:37018/?directConnection=true'
   ```

### PostgreSQL 17.12

1. **Instalar desde los paquetes verificados** ([procedimiento](../provision/postgres/README.md)).
   Guardar el inventario previo de paquetes, transferir `debs/` a `/var/tmp/edge-postgres-36`,
   verificar los 25 SHA-256 en la Pi e instalar con `sudo dpkg -i ./*.deb`.
   **Revisar:** `pi$ psql --version` informa 17.12 y existe el clúster `17/main`.

2. **Configurar el clúster [sin script].** Aplicar los parámetros de
   [`factibilidad.conf`](../provision/postgres/factibilidad.conf) (ADR-007): `shared_buffers` de 64 MB,
   `work_mem` de 2 MB, `max_connections` de 8, `max_parallel_workers_per_gather = 0` y `jit = off`.
   Para los clientes de la Mac, la escucha cambia de `''` a `localhost`. Crear el rol
   `edge_experimento` con contraseña y permiso para crear bases, y permitirle en `pg_hba.conf` la
   conexión por `127.0.0.1` con `scram-sha-256`. La contraseña va en `~/.pgpass` de la Mac, nunca en el
   repositorio.
   **Revisar:** los ajustes efectivos coinciden con los que guardó la validación en
   [`postgres-resultados.json`](../results/raw/validacion/dataset-edge-a-20261127/visitas-50000/postgres-resultados.json)
   (`shared_buffers` de 8192 × 8 kB, `work_mem` de 2048 kB, sin paralelismo).
   **Guardar esos ajustes por corrida:** el ensayo de capacidad no los registró, y ADR-007 lo exige.
   ```sh
   pi$ sudo -u postgres psql -Atc "select name, setting, unit from pg_settings where source <> 'default'"
   ```

3. **Túnel desde la Mac:**
   ```sh
   mac$ ssh -NT -L 127.0.0.1:35432:127.0.0.1:5432 edge-a-usb
   mac$ export EDGE_PG_DSN='host=127.0.0.1 port=35432 user=edge_experimento'
   ```

## Fase 5 · Cargar y verificar el corpus

Una base nueva por motor y tamaño. El recibo es la entrada del runner.

```sh
mac$ mkdir -p recibos
mac$ .venv/bin/python -m dataset.cargar mongo dataset/data/visitas-1000 --base edge_visitas_1000 > recibos/mongo-1000.json
mac$ .venv/bin/python -m dataset.cargar mongo dataset/data/visitas-50000 --base edge_visitas_50000 > recibos/mongo-50000.json
```

Con PostgreSQL, igual, cambiando `mongo` por `postgres` en el motor y en el nombre del recibo.

**Revisar:** cada recibo tiene el `dataset_sha256` del manifiesto. Por ejemplo, con 50 000 visitas
empieza por `5732e82b…`, igual que el de la matriz
([recibos](../results/raw/matriz/edge-a-20261127-v2/recibos/)). Para comprobar la equivalencia entre
motores, el procedimiento es el de [`workloads/README.md`](../workloads/README.md) con
`workloads.verificar capturar` y `comparar`.

## Fase 6 · Ejecutar la matriz

**Con otra placa,** cambiar antes en `runner/final.yaml` el bloque `dispositivo`: `host_ssh` (el alias
SSH), `id` (el hostname que el runner comprueba antes de cada corrida) y `condicion_termica`. Si el
hostname no coincide, el runner se detiene con «El dispositivo no coincide con la configuración».

La matriz tiene 16 celdas: 2 motores × {1 000 visitas: Q1 y Q2 con 1 cliente; 50 000: Q1 y Q2 con 1, 2
y 5 clientes}, con 5 repeticiones válidas por celda. Los parámetros están en
[`runner/final.yaml`](../runner/final.yaml) (D-48, ADR-010). Una campaña cubre un motor, un tamaño y
una consulta, y recorre sus concurrencias:

```sh
mac$ .venv/bin/python -m runner.final mongo --visitas 1000 --consulta q1 \
       --carga recibos/mongo-1000.json --salida results/raw/matriz/<placa>
```

Repetir con `--consulta q2` y luego con `--visitas 50000` y su recibo.

| Código de salida | Significado | Qué hacer |
|---|---|---|
| 3 | Primera válida de una celda o cambio de concurrencia: el runner se pausa | Revisar en la ruta impresa `meta.json`, la telemetría y el número de respuestas. Si está bien, relanzar el mismo comando con `--revisada <RUN_ID>` |
| 0 | La campaña completó todas sus repeticiones | Pasar a la siguiente campaña |
| 1 | Fallo o interrupción, con el intento conservado | Resolver la causa y relanzar con la misma `--salida`: la campaña se reanuda |

Antes de cada repetición, el runner exige tres lecturas del SoC a 46 °C o menos (con 90 s de espera
como máximo), hace 12 s de calentamiento y 5 s de enfriamiento, e interrumpe a los 70 °C o ante un
reinicio, un OOM, un aviso del firmware o la pérdida de la telemetría.
**Revisar:** al terminar, cada celda tiene cinco intentos `completed`; los CSV tienen las 35 columnas
del playbook §12.2, y las de energía vacías por DV-02 ([interpretar los archivos](../runner/README.md#interpretar-los-archivos)).

## Fase 7 · Retirar el motor

MongoDB, desde la Pi. Primero se exportan el log y la evidencia; `limpiar.sh` exige el servidor detenido:

```sh
pi$ pkill -TERM -x mongod; while pgrep -x mongod >/dev/null; do sleep 1; done
pi$ bash /var/tmp/edge-mongo-transfer/limpiar.sh "$montaje"
pi$ bash /var/tmp/edge-mongo-transfer/verificar_limpieza.sh
```

PostgreSQL: `pi$ sudo -n bash limpiar.sh` desde `/var/tmp/edge-postgres-36`. Purga solo el lote del
ensayo y compara el inventario de paquetes con el inicial.

**Revisar:** la verificación termina con «Sin procesos, paquetes, servicios ni puertos de ensayo de
MongoDB o PostgreSQL» ([registro de MongoDB](../results/raw/matriz/edge-a-20261127-v2/mongo-limpieza.txt),
[registro de PostgreSQL](../results/raw/matriz/edge-a-20261127-v2/postgres-limpieza.txt)). Solo entonces
se monta el siguiente motor (Fase 4).

## Fase 8 · Respaldar y regenerar el reporte

1. **Respaldo.** El runner escribe en la Mac mientras mide, así que los resultados ya están fuera de la
   Pi. Lo que vive en la Pi (`/dev/shm`, registros del motor) se copia **antes de reiniciar**, porque
   `/dev/shm` se borra. Versionar los resultados con un commit `data(...)` y una rama por celda o por
   campaña, como en la matriz v2.

2. **Regenerar.**
   ```sh
   mac$ .venv/bin/python -m report.generar
   mac$ (cd report && tectonic main.tex)
   ```
   **Revisar:** el generador se detiene si la matriz está incompleta o si un recibo no coincide con su
   huella. Con los datos versionados, las tablas y las figuras salen idénticas
   ([cierre de T-10](bitacora.md)).

   **Para una campaña nueva:** `report/generar.py` tiene escritas las rutas de esta campaña: la matriz
   `edge-a-20261127-v2`, la validación, la campaña excluida y los ensayos de capacidad, presión de
   memoria y OOM. Si no se cambian, el reporte se regenera con los datos anteriores **sin avisar**. Hay
   que apuntar esas constantes y rutas a las carpetas nuevas antes de generar.

## Si algo falla

| Síntoma | Causa y solución | Evidencia |
|---|---|---|
| `ssh edge-a-usb` da `No route to host` y la interfaz de la Mac está inactiva | El enlace USB no renegoció. Por el hotspot: `ssh edge-a 'sudo -n modprobe -r g_ether && sudo -n systemctl restart edge-a-usb.service'` | [Recuperar Ethernet USB](../telemetry/conexion.md#recuperar-ethernet-usb-desde-el-hotspot) |
| La Mac no enumera la Pi | El cable va por **PWR IN**, no es de datos o pasa por el cortacorriente HW-05 | [Prueba sin el cortacorriente](../telemetry/conexion.md#prueba-sin-el-cortacorriente) |
| El asistente de DietPi no avanza en el primer arranque | Raíz sin redimensionar ni journal | [Bitácora 2026-11-26](bitacora.md) |
| El binario oficial de MongoDB termina con «instrucción ilegal» | El Cortex-A53 es ARMv8.0 y MongoDB ≥ 5.0 exige ARMv8.2-A: usar la build comunitaria 7.0.40 | [ADR-006](decisiones/ADR-006-mongodb.md) |
| El runner sale con 1 por pérdida de telemetría o de SSH | Revisar `oom_kill`, el arranque y el registro del kernel antes de reintentar; la Pi puede haber sufrido un OOM | [OOM de MongoDB](../report/oom-mongodb-verificado.md) |
| La corrida espera la temperatura de inicio | El SoC está por encima de 46 °C: dejar enfriar la placa sin desconectarla | [`final.yaml`](../runner/final.yaml) |
| Se perdió un resultado al reiniciar | `/dev/shm` es volátil: copiar antes de reiniciar | [Fase 0](../telemetry/fase0.md) |

## Pasos sin script

Para repetir el experimento con trazabilidad completa, estos pasos deberían convertirse en scripts:

1. Arranque persistente de `mongod` para la matriz (Fase 4, MongoDB, paso 2).
2. Configuración del clúster de PostgreSQL para TCP local y el rol `edge_experimento` (Fase 4,
   PostgreSQL, paso 2), con el registro de sus ajustes efectivos por corrida.
3. Ajustes de DietPi posteriores al primer arranque (Fase 1, paso 4).
4. Selección de la campaña en `report/generar.py`: hoy sus rutas están escritas en el código (Fase 8);
   deberían pasarse como argumento.
