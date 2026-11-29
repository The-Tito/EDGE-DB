# Runbook · Repetir la matriz formal en la Raspberry Pi Zero 2 W

Pasos para repetir la **matriz formal** del experimento (16 celdas, 80 corridas válidas), desde grabar la
microSD hasta consolidar los resultados. Reúne lo que se ejecutó en la Raspberry A del 2026-11-26 al
2026-11-28 y remite a los scripts del repositorio.

> **Estado de verificación (D-57).** Cada paso cita la evidencia de su ejecución real en la Raspberry A.
> Los comandos se comprobaron en la Mac el 2026-11-28: los scripts existen y aceptan las opciones
> citadas, los bloques de shell tienen sintaxis válida, los enlaces existen y el corpus regenerado
> reproduce las huellas de los manifiestos. El runbook completo **no se volvió a ensayar en la placa**,
> porque desde esa fecha no hay acceso a ella.
>
> Hay dos marcas:
> - **[sin registro]** El paso se hizo, pero sus comandos no quedaron registrados. Se da la forma
>   compatible con el resultado registrado.
> - **[propuesta]** El comando se escribió para este runbook y nunca se ejecutó así. Es la forma estándar
>   de lograr el estado que exige el paso siguiente.

## Alcance

- **Incluye** la preparación de la placa, la red, un motor a la vez, la carga del corpus, la matriz
  formal, el retiro de cada motor y la consolidación de los resultados.
- **No incluye** la selección del sistema operativo (`sistema-operativo.md`), la factibilidad de cada
  motor (`factibilidad.md`) ni los ensayos de capacidad, presión de memoria y OOM. Cada uno tiene su
  procedimiento en su carpeta de `report/` o `results/raw/`.
- **El reporte LaTeX es de esta campaña.** `report/generar.py` combina la matriz con todos esos ensayos y
  tiene escritas sus rutas. Con una campaña nueva, la fase 8 la consolida y grafica; no regenera el
  reporte ([Limitaciones](#limitaciones)).

## Convenciones

- `mac$` es una terminal en la Mac, en la raíz del repositorio. `pi$` es una sesión SSH en la Pi.
  `<placa>` es el identificador de la campaña, por ejemplo `edge-a-20261127-v2`.
- **Revisar** es el resultado esperado. Si no se cumple, no se avanza y se consulta
  [Si algo falla](#si-algo-falla).
- Los tiempos salen de los registros de las corridas. Si un paso no dejó registro de duración, se
  indica «sin registro».
- Nunca se suben al repositorio la llave SSH, las contraseñas, `dataset/data/` ni los paquetes y
  artefactos descargados: se guardan fuera del clon, en `~/edge-db-descargas/`.

## Material

| Pieza | Detalle | Inventario |
|---|---|---|
| Placa | Raspberry Pi Zero 2 WH (con GPIO soldado; Linux la reporta como Zero 2 W Rev 1.0), con la carcasa metálica disipadora cerrada | HW-01, HW-02 |
| microSD | ADATA microSDHC de 32 GB, A1 | HW-03 |
| Cable | USB-A a micro-USB **de datos**, conectado directo al puerto **USB** de la Pi, sin el cortacorriente HW-05 | HW-04 |
| Mac | Apple Silicon con Python 3.13.2, Tectonic, pre-commit, Git y Raspberry Pi Imager 2.0.12 | `CLAUDE.md` §Entorno |
| Hotspot | Hotspot Wi-Fi de un celular en 2.4 GHz: para el primer arranque y para recuperar el acceso | D-31 |
| Consola | Monitor mini-HDMI y teclado por OTG, solo si se pierden el USB y el Wi-Fi | [`hardware/README.md`](../hardware/README.md#acceso-a-raspberry-a) |

**Alimentación.** Durante la matriz, la Pi se alimenta por el puerto **USB**, que también lleva los datos
(D-43). El puerto **PWR IN** solo da alimentación; se usó en la selección del sistema operativo (D-34),
no en este montaje.

## Resumen de tiempos

| Fase | Duración registrada | Evidencia |
|---|---|---|
| 1. microSD y DietPi | Sin registro | [Bitácora 2026-11-26](bitacora.md) |
| 2. Red USB y acceso | Sin registro | [Conexión](../telemetry/conexion.md) |
| 3. Línea base en reposo | 10 min (602 muestras) | [Fase 0](../telemetry/fase0.md) |
| 4. Montaje de un motor | Sin registro | [Instalación](../results/raw/matriz/edge-a-20261127-v2/mongo-instalacion.txt) |
| 5. Carga de 50 000 visitas | 7,6 s en MongoDB y 14,3 s en PostgreSQL | [Recibos](../results/raw/matriz/edge-a-20261127-v2/recibos/) |
| 6. Matriz | Unos 1 h 44 min por motor | [Matriz v2](../results/raw/matriz/edge-a-20261127-v2/) |
| 8. Consolidar | Minutos en la Mac | [`results/README.md`](../results/README.md) |

Por celda, las cinco repeticiones tomaron unos 4 min con 1 000 visitas, 5 min con Q2 de 50 000 visitas
y 27 min con Q1 de 50 000 visitas. Con los dos motores y la preparación, el plan estimó de 3,5 a 4 h
([etapa 6](../context/etapas/etapa-6.md)).

## Orden general

Las fases 0 a 3 se hacen una vez. Las fases 4 a 7 se repiten **por motor**: primero MongoDB completo
(montar, cargar, medir, retirar) y después PostgreSQL. Nunca hay dos motores instalados o activos a la
vez (regla 8). La fase 8 cierra la campaña.

## Fase 0 · Preparar la Mac

1. **Clonar el repositorio** y usar la rama de la entrega (`main`, etiqueta `v1.0.0`; antes del release,
   `develop`).
   ```sh
   mac$ git clone https://github.com/The-Tito/EDGE-DB.git && cd EDGE-DB
   mac$ git tag --list 'v*'          # si aparece v1.0.0, el release existe
   mac$ git checkout v1.0.0          # o, si todavía no existe: git checkout develop
   ```

2. **Entorno de Python 3.13**, idealmente 3.13.2, la versión con la que se generaron los manifiestos.
   Otra versión 3.13.x sirve si el paso 3 reproduce las huellas; si no las reproduce, se instala la 3.13.2
   desde <https://www.python.org/downloads/release/python-3132/> y se recrea el entorno con ella.
   ```sh
   mac$ python3.13 -m venv .venv
   mac$ .venv/bin/pip install -r runner/requirements.txt -r runner/requirements-figuras.txt
   mac$ pre-commit install
   ```
   **Revisar:** `.venv/bin/python -m runner.final --help` muestra `--visitas`, `--consulta`, `--carga`,
   `--salida` y `--revisada`.

3. **Corpus**, con la semilla fija `20261127`. No se versiona.
   ```sh
   mac$ .venv/bin/python -m dataset.generador
   ```
   **Revisar:** el programa imprime una huella por tamaño. La de `visitas-1000` empieza por
   `a5df9c1d…` y la de `visitas-50000`, por `5732e82b…`, igual que en
   [`dataset/manifiestos/`](../dataset/manifiestos/). Tarda menos de un segundo.

4. **Llave SSH dedicada.** En el experimento se usó una llave propia del proyecto. Si no existe
   `~/.ssh/edge_db` [propuesta]:
   ```sh
   mac$ ssh-keygen -t ed25519 -f ~/.ssh/edge_db -C edge-db
   ```

5. **Artefactos de MongoDB.** Los dos nombres exactos están en
   [`artefactos.sha256`](../provision/mongo/artefactos.sha256). El primero es el *asset* de la
   [publicación comunitaria r7.0.40](https://github.com/themattman/mongodb-raspberrypi-binaries/releases/tag/r7.0.40-rpi-unofficial).
   El segundo viene del archivo histórico de Debian, que lo entrega con su hash como nombre; por eso se
   guarda con `-o` ([fuentes](../provision/mongo/README.md)).
   ```sh
   mac$ M=~/edge-db-descargas/mongo && mkdir -p "$M"
   mac$ curl -fL -o "$M/mongodb.ce.pi4.r7.0.40.tar.gz" \
          https://github.com/themattman/mongodb-raspberrypi-binaries/releases/download/r7.0.40-rpi-unofficial/mongodb.ce.pi4.r7.0.40.tar.gz
   mac$ curl -fL -o "$M/libssl1.1_1.1.1w-0+deb11u8_arm64.deb" \
          https://snapshot.debian.org/file/211e9b6e8030213a097192a1d3b83b99c71ceba3
   mac$ (cd "$M" && shasum -a 256 -c "$OLDPWD/provision/mongo/artefactos.sha256")
   ```
   **Revisar:** los dos archivos dicen `OK`.

6. **Paquetes de PostgreSQL.** La Pi no tiene Internet por USB, así que el lote se descarga en la Mac. Las
   25 URL exactas que eligió APT están registradas en
   [`apt-uris.txt`](../results/raw/factibilidad/postgres/edge-a-20261127/apt-uris.txt), y sus SHA-256,
   en [`sha256-debian.txt`](../results/raw/factibilidad/postgres/edge-a-20261127/sha256-debian.txt).
   ```sh
   mac$ E=results/raw/factibilidad/postgres/edge-a-20261127
   mac$ D=~/edge-db-descargas/debs && mkdir -p "$D"
   mac$ grep "^'http" "$E/apt-uris.txt" | tr -d "'" | while read -r url nombre _; do
          curl -fL -o "$D/$nombre" "$url"
        done
   mac$ cp "$E/sha256-debian.txt" "$D/" && (cd "$D" && shasum -a 256 -c sha256-debian.txt)
   ```
   Cada archivo se guarda con el nombre que registró APT (segundo campo de cada línea), que es el que
   espera `sha256-debian.txt`. Con `curl -O` el nombre saldría de la URL, codificado (`%2b`, `%3a`), y
   14 comprobaciones fallarían.
   **Revisar:** 25 archivos `.deb` y 25 líneas `OK`.
   Si `deb.debian.org` ya no sirve alguna versión, se obtiene del archivo histórico
   <https://snapshot.debian.org/> con el mismo nombre de archivo, y su SHA-256 debe coincidir.

## Fase 1 · Grabar la microSD y preparar DietPi

1. **Imagen.** `DietPi_RPi234-ARMv8-Trixie.img.xz`, de la URL de
   [`imagen.txt`](../results/raw/analisis/so/dietpi/imagen.txt).
   ```sh
   mac$ cd ~/edge-db-descargas && curl -fLO https://dietpi.com/downloads/images/DietPi_RPi234-ARMv8-Trixie.img.xz
   mac$ shasum -a 256 DietPi_RPi234-ARMv8-Trixie.img.xz; cd -
   ```
   **Revisar:** el hash del experimento empieza por `5235ae57…`. DietPi publica la imagen con un nombre
   fijo y no conserva las anteriores: si el hash es otro, la imagen es más nueva. Anotar el hash nuevo
   y seguir; las versiones se registran en el paso 3.

2. **Grabar** con Raspberry Pi Imager 2.0.12, eligiendo *Use custom* y la imagen. Antes del primer
   arranque, editar la partición de arranque de la microSD. Imager la expulsa al terminar: se saca y se
   vuelve a insertar, y la Mac la monta como un volumen de la partición de arranque (`/Volumes/bootfs` o
   similar).
   - **`dietpi.txt`:** `AUTO_SETUP_SWAPFILE_SIZE=0` (registrado). **[propuesta]** Además:
     `AUTO_SETUP_NET_HOSTNAME=edge-a`, `AUTO_SETUP_TIMEZONE=America/Mexico_City`,
     `AUTO_SETUP_NET_WIFI_ENABLED=1` y `AUTO_SETUP_SSH_PUBKEY=` con el contenido de `~/.ssh/edge_db.pub`.
   - **`dietpi-wifi.txt`:** `aWIFI_SSID[0]` y `aWIFI_KEY[0]` del hotspot. La contraseña del Wi-Fi no se
     guarda en el repositorio.

3. **Primer arranque**, con la Pi conectada por el puerto USB a la Mac y el hotspot encendido.
   - **Encontrar la Pi.** La Mac tiene que estar conectada al mismo hotspot; el 2026-11-26 la Pi no
     apareció mientras la Mac estaba en otra red. Buscar la IP de la Pi en la lista de dispositivos
     conectados del celular. `mac$ ping edge-a.local` solo funciona si la imagen trae mDNS, y
     `mac$ arp -a` solo muestra los equipos con los que la Mac ya se comunicó. En el experimento, la Pi
     tuvo la dirección `172.20.10.3`.
   - **Entrar como `root`:** con la llave si se configuró `AUTO_SETUP_SSH_PUBKEY`. Si no, primero se
     instala la llave con la contraseña inicial de DietPi, `dietpi`:
     `mac$ ssh-copy-id -i ~/.ssh/edge_db.pub root@<ip de la Pi>`. Así el paso 4 encuentra
     `/root/.ssh/authorized_keys`.
   - **Si el asistente de DietPi aparece al entrar,** se sale de él (sin responder) para revisar primero
     la raíz y la versión; vuelve a aparecer en el siguiente inicio de sesión.
   - **Lo que pasó en el experimento:** DietPi no terminó solo. Quedó en 10.8.2 y en la etapa 0, con la
     raíz sin redimensionar.

     **Raíz sin redimensionar.** Si `df -h /` muestra menos de 1 GiB, se mira primero la partición con
     `pi$ lsblk -o NAME,SIZE /dev/mmcblk0`. El marcador de abajo solo agranda el sistema de archivos
     dentro de una partición que **ya** ocupa la tarjeta (unos 29 GB en `mmcblk0p2`), que fue el caso
     registrado. Si la partición sigue chica, no se crea el marcador: se ejecuta solo
     `systemctl enable dietpi-fs_partition_resize.service && reboot`, que agranda las dos [propuesta].
     Con la partición ya extendida:
     ```sh
     pi$ touch /boot/dietpi_skip_partition_resize
     pi$ systemctl enable dietpi-fs_partition_resize.service && reboot
     ```
     Después del reinicio, `df -h /` debe mostrar unos 29 GB [sin registro: los comandos son la forma
     compatible con lo registrado en la bitácora].

     **Actualización a 10.9.3.** Se lanzó el actualizador como servicio transitorio, para que siguiera
     aunque se cortara el SSH. Comando [propuesta]:
     ```sh
     pi$ systemd-run --unit=dietpi-update /boot/dietpi/dietpi-update 1
     pi$ journalctl -fu dietpi-update      # seguir el avance; Ctrl+C no lo detiene
     ```
     Si se corta el SSH, al volver a entrar `systemctl status dietpi-update` dice si sigue activo. Al
     terminar se reinicia la Pi con `reboot` y se comprueba la versión.
   - **Asistente inicial** (en la sesión SSH de `root`): definir las contraseñas nuevas, elegir la
     instalación mínima sin software adicional, conservar la consola UART y rechazar la encuesta.

   **Revisar:**
   ```sh
   pi$ cat /boot/dietpi/.version; uname -r; cat /proc/swaps; df -h /
   ```
   Lo esperado es DietPi 10.9.3 con el kernel `6.18.60+rpt-rpi-v8`, sin swap (solo el encabezado en
   `/proc/swaps`) y la raíz de unos 29 GB. **Si DietPi ya instala una versión posterior,** se acepta y
   se registra en el inventario de la fase 3: el resultado deja de ser idéntico al del experimento, y
   esa diferencia se declara.

4. **Usuario `edge` [propuesta].** El experimento usó `edge`, con la llave dedicada y `sudo` sin
   contraseña; DietPi no lo crea desde `dietpi.txt`.
   Si falta `sudo` o `adduser`, se instalan antes, mientras la Pi todavía tiene Internet por el hotspot:
   `pi$ apt-get install -y sudo adduser`.
   ```sh
   pi$ adduser --disabled-password --gecos "" edge
   pi$ install -d -m 700 -o edge -g edge /home/edge/.ssh
   pi$ install -m 600 -o edge -g edge /root/.ssh/authorized_keys /home/edge/.ssh/authorized_keys
   pi$ echo 'edge ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/edge && chmod 440 /etc/sudoers.d/edge
   ```
   **Revisar:** `mac$ ssh -i ~/.ssh/edge_db edge@<ip> 'hostname; sudo -n id -u'` devuelve `edge-a` y `0`.

5. **Comprobar el estado de DietPi.** No hay que cambiar nada: son los estados que se verificaron tras
   la instalación mínima (D-41, [bitácora 2026-11-26](bitacora.md)).
   ```sh
   pi$ iw dev wlan0 get power_save; findmnt -no FSTYPE /var/log; ls -d /run/log/journal
   pi$ systemctl is-enabled apt-daily.timer apt-daily-upgrade.timer; vcgencmd get_mem gpu
   ```
   **Revisar:** `Power save: off`, `tmpfs`, la carpeta existe, los temporizadores de APT aparecen como
   `masked` y la GPU tiene `gpu=16M`. Si alguno difiere, se registra antes de medir.
   [`sistema-operativo.md`](sistema-operativo.md#8-ajustes-propuestos-para-dietpi-paso-15-a-03) §8 es la
   propuesta previa a esa verificación; no la sustituye.

## Fase 2 · Red USB y acceso desde la Mac

1. **Alias por el hotspot.** Es el bloque que se usó en el experimento. `<ip de la Pi>` es la dirección
   de la Pi en la red del hotspot, no la del celular. `HostKeyAlias` da un nombre fijo a la huella de la
   Pi, y los dos alias lo comparten.
   ```
   Host edge-a
       HostName <ip de la Pi>
       User edge
       Port 22
       IdentityFile ~/.ssh/edge_db
       IdentitiesOnly yes
       UserKnownHostsFile ~/.ssh/edge_db_known_hosts
       HostKeyAlias <ip de la Pi>
       StrictHostKeyChecking yes
   ```
   Con `StrictHostKeyChecking yes`, la huella se registra una sola vez y antes se compara [propuesta]:
   ```sh
   pi$  dropbearkey -y -f /etc/dropbear/dropbear_ed25519_host_key | grep Fingerprint
   mac$ ssh-keyscan -t ed25519 <ip de la Pi> | ssh-keygen -lf -
   ```
   El primero se ejecuta en la sesión de `root` que ya está abierta; DietPi usa Dropbear como servidor
   SSH. Si las dos huellas coinciden, se registra:
   `mac$ ssh-keyscan -t ed25519 <ip de la Pi> | sed 's/^[^ ]*/<ip de la Pi>/' >> ~/.ssh/edge_db_known_hosts`.
   **Revisar:** `ssh edge-a hostname` devuelve `edge-a`.

2. **Modo periférico.** Agregar al final de `/boot/config.txt` de la Pi la línea
   `dtoverlay=dwc2,dr_mode=peripheral`, y antes respaldar el archivo como se hizo en el experimento
   ([conexión](../telemetry/conexion.md#estado-de-ethernet-por-usb)):
   ```sh
   pi$ sudo cp /boot/config.txt /root/edge-a04-config.txt.antes
   pi$ echo 'dtoverlay=dwc2,dr_mode=peripheral' | sudo tee -a /boot/config.txt
   ```

3. **Servicio de Ethernet por USB.**
   ```sh
   mac$ scp telemetry/edge-a-usb.service edge-a:/tmp/
   pi$  sudo install -m 644 /tmp/edge-a-usb.service /etc/systemd/system/
   pi$  sudo systemctl enable edge-a-usb.service && sudo reboot
   ```
   Las direcciones MAC del servicio son las que se fijaron para la Raspberry A. Con otra placa se pueden
   conservar o sustituir por otras dos direcciones locales; lo importante es que no cambien entre
   reinicios, para que la Mac reconozca siempre la misma interfaz.
   **Revisar:** tras el reinicio, `pi$ ip -br link show usb0` dice `UP` y
   `mac$ networksetup -listallhardwareports` muestra el *RNDIS/Ethernet Gadget*, que en la Mac del
   experimento fue `en10`. Si macOS pide permitir el accesorio, aceptarlo.

4. **Alias por USB.**
   ```
   Host edge-a-usb
       HostName fe80::c89c:edff:fee1:68aa%%en10
       User edge
       Port 22
       IdentityFile ~/.ssh/edge_db
       IdentitiesOnly yes
       UserKnownHostsFile ~/.ssh/edge_db_known_hosts
       HostKeyAlias <ip de la Pi>
       StrictHostKeyChecking yes
   ```
   La dirección sale de `pi$ ip -6 addr show usb0 scope link`, y `en10`, del nombre de la interfaz en la
   Mac ([acceso sin hotspot](../telemetry/conexion.md#acceso-operativo-sin-hotspot--d-43)). **El `%` se
   escribe doble:** en `ssh_config`, un `%` solo inicia una sustitución y `ssh` falla con
   «percent_expand: failed». Por la misma razón, `telemetry/red.py` duplica el `%`.
   **Revisar:** `ssh edge-a-usb hostname` devuelve `edge-a` y `ssh edge-a-usb 'sudo -n id -u'`
   devuelve `0`.

5. **Apagar el hotspot.** Con el acceso USB comprobado, se apaga el hotspot del celular: `wlan0` queda
   abajo durante las mediciones y la Pi conserva su configuración de Wi-Fi. Para recuperar el acceso
   basta con volver a encender el hotspot.
   **Revisar:** `ssh edge-a-usb 'ip -br link show wlan0'` no dice `UP`.

## Fase 3 · Inventario, reloj y línea base

1. **Inventario.**
   ```sh
   mac$ mkdir -p results/raw/matriz/<placa>
   mac$ ssh edge-a-usb 'sudo -n bash -s -- --json' < hardware/inventario.sh > hardware/<placa>.json
   ```
   **Revisar:** el modelo, DietPi, el kernel, la RAM y la microSD coinciden con
   [`edge-a.json`](../hardware/edge-a.json). Si difieren, se anota antes de medir.

2. **Línea base en reposo** (fase 0 del playbook). Se reinicia la Pi y se espera a que vuelva a
   responder por USB, sin abrir otras sesiones:
   ```sh
   mac$ ssh edge-a-usb 'sudo -n reboot'; sleep 30
   mac$ until ssh -o ConnectTimeout=5 edge-a-usb true 2>/dev/null; do sleep 5; done
   ```
   Si pasan 3 min sin respuesta, ver la primera fila de [Si algo falla](#si-algo-falla). Después:
   ```sh
   mac$ scp telemetry/muestreador.sh edge-a-usb:/dev/shm/
   mac$ ssh edge-a-usb 'mkdir /dev/shm/base && sudo -n bash /dev/shm/muestreador.sh 602 /dev/shm/base/muestras.csv'
   mac$ mkdir -p results/raw/fase0/<placa> && scp edge-a-usb:/dev/shm/base/muestras.csv results/raw/fase0/<placa>/
   mac$ .venv/bin/python telemetry/resumir-fase0.py results/raw/fase0/<placa>/muestras.csv
   ```
   El muestreo dura unos 10 min y la sesión queda abierta mientras tanto. Se copia **antes de
   reiniciar**, porque `/dev/shm` se borra.
   **Revisar:** el resumen reporta unos 600 s, `throttled` en `0x0` y ningún OOM
   ([fase 0](../telemetry/fase0.md)).

## Fase 4 · Montar un motor

### MongoDB 7.0.40

1. **Preflight, primera parte.** Se reinicia la Pi (como en la fase 3) y se registra su estado antes de
   instalar. El registro de la matriz v2 tiene este contenido, más el puerto del motor, que se agrega en
   el paso 3 ([preflight](../results/raw/matriz/edge-a-20261127-v2/mongo-preflight.txt)).
   ```sh
   mac$ scp provision/mongo/verificar_limpieza.sh edge-a-usb:/dev/shm/
   mac$ ssh edge-a-usb 'bash /dev/shm/verificar_limpieza.sh; hostname; uname -m; uname -r;
          cat /proc/sys/kernel/random/boot_id; cat /proc/swaps; df -h /; grep MemAvailable /proc/meminfo;
          vcgencmd measure_temp; vcgencmd get_throttled; ip -br addr show usb0' \
          > results/raw/matriz/<placa>/mongo-preflight.txt 2>&1
   mac$ .venv/bin/python telemetry/red.py edge-a-usb > results/raw/matriz/<placa>/mongo-red-antes.csv
   ```
   **Revisar:** la primera línea es «Sin procesos, paquetes, servicios ni puertos de ensayo de MongoDB o
   PostgreSQL», `throttled=0x0`, unos 400 MB en `MemAvailable` y swap vacío. `red.py` escribe un CSV con
   encabezado y 20 intercambios por SSH, con el RTT y el desfase de reloj de cada uno.

2. **Transferir e instalar** ([procedimiento](../provision/mongo/README.md)).
   ```sh
   mac$ ssh edge-a-usb 'mkdir -p /var/tmp/edge-mongo-transfer'
   mac$ scp ~/edge-db-descargas/mongo/* provision/mongo/*.sh provision/mongo/artefactos.sha256 provision/mongo/factibilidad.yaml \
          edge-a-usb:/var/tmp/edge-mongo-transfer/
   pi$  cd /var/tmp/edge-mongo-transfer && montaje=$(bash instalar.sh . 2> instalacion.txt) && echo "$montaje"
   mac$ scp edge-a-usb:/var/tmp/edge-mongo-transfer/instalacion.txt results/raw/matriz/<placa>/mongo-instalacion.txt
   ```
   `instalar.sh` imprime la ruta del montaje (`/var/tmp/edge-mongo-37.XXXXXXXX`). **Anotarla:** las fases 4
   y 7 la usan como `$montaje`, y la variable se pierde al abrir otra sesión SSH. En una sesión nueva se
   vuelve a asignar con `montaje=<ruta anotada>`.
   **Revisar:** `instalacion.txt` empieza con «Sin procesos, paquetes, servicios ni puertos de ensayo de
   MongoDB o PostgreSQL», los dos hashes dicen `OK` y `mongod --version` informa `7.0.40`
   ([registro de la matriz](../results/raw/matriz/edge-a-20261127-v2/mongo-instalacion.txt)).

3. **Iniciar el servidor [sin registro].** Con [`factibilidad.yaml`](../provision/mongo/factibilidad.yaml):
   solo `127.0.0.1:27018` y una caché de WiredTiger de 0,25 GiB. El comando es el de `iniciar()` en
   [`probar.sh`](../provision/mongo/probar.sh), lanzado en segundo plano para que siga activo. No se
   ejecuta `probar.sh`, que es la prueba de factibilidad.
   ```sh
   pi$ cd "$montaje" && LD_LIBRARY_PATH="$PWD/openssl11" setsid ./mongod --config "$PWD/factibilidad.yaml" \
         --dbpath "$PWD/db" --logpath "$PWD/mongod.log" --logappend </dev/null >/dev/null 2>&1 &
   ```
   ```sh
   pi$ until ss -ltn | grep -q '127.0.0.1:27018'; do sleep 1; done; ss -ltn | grep 27018
   ```
   **Revisar:** aparece `127.0.0.1:27018` en menos de un minuto. Si no, el motivo está en
   `$montaje/mongod.log`. Se completa el preflight desde la Mac:
   `mac$ ssh edge-a-usb "ss -ltn | grep 27018" >> results/raw/matriz/<placa>/mongo-preflight.txt`.

4. **Túnel.** En una terminal que queda abierta toda la campaña:
   ```sh
   mac$ ssh -NT -L 127.0.0.1:37018:127.0.0.1:27018 edge-a-usb
   ```
   En la terminal donde corren el cargador y el runner (otra distinta):
   ```sh
   mac$ export EDGE_MONGO_URI='mongodb://127.0.0.1:37018/?directConnection=true'
   ```

### PostgreSQL 17.12

Se monta solo después de retirar MongoDB (fase 7).

1. **Preflight**, después de reiniciar la Pi como en la fase 3. Este registro no se conservó en la
   matriz v2 y debe hacerse.
   ```sh
   mac$ scp provision/mongo/verificar_limpieza.sh edge-a-usb:/dev/shm/
   mac$ ssh edge-a-usb 'bash /dev/shm/verificar_limpieza.sh; hostname; uname -m; uname -r;
          cat /proc/sys/kernel/random/boot_id; cat /proc/swaps; df -h /; grep MemAvailable /proc/meminfo;
          vcgencmd measure_temp; vcgencmd get_throttled; ip -br addr show usb0' \
          > results/raw/matriz/<placa>/postgres-preflight.txt 2>&1
   mac$ .venv/bin/python telemetry/red.py edge-a-usb > results/raw/matriz/<placa>/postgres-red-antes.csv
   ```
   **Revisar:** lo mismo que en MongoDB.

2. **Transferir, verificar e instalar** ([procedimiento](../provision/postgres/README.md)). La carpeta
   tiene que ser `/var/tmp/edge-postgres-36`, porque `limpiar.sh` lo exige.
   ```sh
   mac$ ssh edge-a-usb 'mkdir -p /var/tmp/edge-postgres-36'
   mac$ scp -r ~/edge-db-descargas/debs provision/postgres/limpiar.sh provision/postgres/factibilidad.conf \
       provision/mongo/verificar_limpieza.sh edge-a-usb:/var/tmp/edge-postgres-36/
   pi$  cd /var/tmp/edge-postgres-36
   pi$  dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' > paquetes-antes.txt
   pi$  (cd debs && sha256sum -c sha256-debian.txt) && sudo dpkg -i debs/*.deb
   ```
   **Revisar:** 25 líneas `OK`, `pi$ psql --version` informa 17.12 y `pi$ pg_lsclusters` muestra
   `17 main 5432 online`.

3. **Configurar el clúster [propuesta].** Los parámetros son los de
   [`factibilidad.conf`](../provision/postgres/factibilidad.conf) (ADR-007), salvo la escucha: los
   clientes de la Mac llegan por el túnel a `localhost`. El rol y la base de datos no quedaron
   registrados.
   ```sh
   pi$ cd /var/tmp/edge-postgres-36
   pi$ sed "s/^listen_addresses = ''/listen_addresses = 'localhost'/" factibilidad.conf \
         | sudo tee /etc/postgresql/17/main/conf.d/edge.conf
   pi$ echo 'host all edge_experimento 127.0.0.1/32 scram-sha-256' | sudo tee -a /etc/postgresql/17/main/pg_hba.conf
   pi$ sudo systemctl restart postgresql@17-main
   pi$ sudo -u postgres psql -c "CREATE ROLE edge_experimento LOGIN CREATEDB PASSWORD '<contraseña>'"
   pi$ for n in 1000 50000; do sudo -u postgres createdb -O edge_experimento edge_visitas_$n; done
   ```
   Debian lee `conf.d/` al final de `postgresql.conf`, así que estos valores tienen prioridad. En la
   Mac, `~/.pgpass` lleva la línea
   `127.0.0.1:35432:*:edge_experimento:<contraseña>`, con el puerto del túnel, y permisos `600`.
   **Revisar:** los ajustes efectivos coinciden con los que guardó la validación en
   [`postgres-resultados.json`](../results/raw/validacion/dataset-edge-a-20261127/visitas-50000/postgres-resultados.json):
   `shared_buffers` de 8192 × 8 kB, `work_mem` de 2048 kB, `hash_mem_multiplier` de 2,
   `max_connections` de 8, `max_parallel_workers_per_gather` de 0 y `jit` en `off`.
   **Registrarlos una vez por campaña**, antes de la primera corrida. El ensayo de capacidad no lo hizo,
   y ADR-007 lo exige:
   ```sh
   mac$ ssh edge-a-usb "sudo -u postgres psql -Atc \"select name, setting, unit from pg_settings where source <> 'default'\"" \
          > results/raw/matriz/<placa>/postgres-ajustes.txt
   ```

4. **Túnel**, en una terminal que queda abierta:
   ```sh
   mac$ ssh -NT -L 127.0.0.1:35432:127.0.0.1:5432 edge-a-usb
   ```
   Y en la terminal del cargador y del runner:
   ```sh
   mac$ export EDGE_PG_DSN='host=127.0.0.1 port=35432 user=edge_experimento'
   ```

## Fase 5 · Cargar y verificar el corpus

Una base nueva por motor y tamaño. En MongoDB, la base se crea al cargar; en PostgreSQL, se creó en la
fase 4. Los recibos se guardan en la carpeta de la campaña, donde los busca la consolidación.

```sh
mac$ R=results/raw/matriz/<placa>/recibos && mkdir -p "$R"
mac$ for n in 1000 50000; do
       .venv/bin/python -m dataset.cargar mongo dataset/data/visitas-$n --base edge_visitas_$n > "$R/mongo-$n.json"
     done
```

En PostgreSQL es igual, cambiando `mongo` por `postgres` en el motor y en el nombre del recibo.

**Revisar:** cada recibo tiene el `dataset_sha256` de su tamaño: `a5df9c1d…` con 1 000 visitas y
`5732e82b…` con 50 000 ([recibos de la matriz](../results/raw/matriz/edge-a-20261127-v2/recibos/)).
El cargador verifica la carga contra el manifiesto antes de escribir el recibo.

La equivalencia de las respuestas entre motores ya se demostró en la validación
([evidencia](../results/raw/validacion/dataset-edge-a-20261127/)), y el runner compara cada respuesta
con esa referencia. Repetirla es opcional. Si se repite, `workloads.verificar capturar` se ejecuta
mientras el motor sigue montado, antes de la fase 7 ([procedimiento](../workloads/README.md)).

## Fase 6 · Ejecutar la matriz

**Antes de empezar:**
- La Mac no debe dormir durante cada campaña: se ejecuta `caffeinate -i` en otra terminal.
- **Con otra placa,** hay que cambiar en `runner/final.yaml` el bloque `dispositivo`: `host_ssh` (el
  alias SSH), `id` (el hostname que el runner comprueba antes de cada corrida) y `condicion_termica`
  (`con_disipador` o `sin_disipador`). Si el hostname no coincide, el runner se detiene con «El
  dispositivo no coincide con la configuración».

La matriz tiene 16 celdas: 2 motores × {1 000 visitas: Q1 y Q2 con 1 cliente; 50 000: Q1 y Q2 con 1, 2
y 5 clientes} × 5 repeticiones válidas. Los parámetros están en
[`runner/final.yaml`](../runner/final.yaml) (D-48, ADR-010). Hay cuatro campañas por motor y se ejecutan en
este orden, el de la matriz v2: 1 000/Q1, 1 000/Q2, 50 000/Q1 y 50 000/Q2. Cada una recorre sus
concurrencias:

```sh
mac$ .venv/bin/python -m runner.final mongo --visitas 1000 --consulta q1 \
       --carga results/raw/matriz/<placa>/recibos/mongo-1000.json --salida results/raw/matriz/<placa>
```

| Código de salida | Significado | Qué hacer |
|---|---|---|
| 3 | Primera válida de una celda o de una concurrencia nueva: el runner se pausa e imprime la ruta del intento | Revisarla con los criterios de abajo. Si los cumple, relanzar el mismo comando con `--revisada <RUN_ID>`, donde el identificador es el nombre de la carpeta impresa |
| 0 | La campaña completó todas sus repeticiones | Pasar a la siguiente campaña |
| 1 | Fallo o interrupción, con el intento conservado | Resolver la causa y relanzar con la misma `--salida`: la campaña se reanuda |
| 2 | Error de uso antes de medir: el recibo no corresponde a la base, la carpeta de salida es de una campaña con otros parámetros o el `--revisada` no es el intento pendiente | Leer el mensaje, corregir el argumento y relanzar. No se midió nada |

**Criterios para aprobar la primera corrida** ([etapa 6](../context/etapas/etapa-6.md), §6.1, pasos 4 y 5).
En el `meta.json` de la ruta impresa:
- `status` es `completed`;
- `duracion_medida_s` cubre la ventana de `final.yaml`;
- `intervalo_telemetria.muestras` tiene muestras y `estado_final.throttled` es `0x0`;
- `estado_final.oom_kill` es igual a `estado_inicial.oom_kill`, es decir, no hubo un OOM nuevo;
- la validación canónica pasó: el runner compara cada respuesta con la referencia, y si una difiere el
  intento no queda `completed`.

Si `consultas_completas` es menor que 100, el P99 tiene soporte limitado: se conserva el intento y se
anota. Si una celda falla dos veces seguidas por la misma causa, se detiene la campaña y se diagnostica
antes de reintentar.

El runner exige, antes de cada repetición, tres lecturas del SoC a 46 °C o menos, con 90 s de espera como
máximo. Después hace 12 s de calentamiento y 5 s de enfriamiento. Interrumpe a los 70 °C y ante un
reinicio, un OOM, un aviso del firmware o la pérdida de la telemetría.

**Revisar al terminar un motor:**
```sh
mac$ grep -h '"status"' results/raw/matriz/<placa>/mongo/visitas-*/*/*/meta.json | sort | uniq -c
```
Debe haber al menos 40 `completed`: 8 celdas × 5. La primera corrida de cada celda, la que se aprobó con
`--revisada`, cuenta entre esas cinco; en la matriz v2 hubo exactamente 40 por motor. Los intentos fallidos o interrumpidos se conservan con
su causa. Cada `matriz.csv` tiene las 35 columnas del playbook §12.2, con las de energía vacías por DV-02
(las columnas son las de `corrida.csv`, descritas en
[interpretar los archivos](../runner/README.md#interpretar-los-archivos)).

## Fase 7 · Exportar y retirar el motor

### MongoDB

1. **Exportar** el log del servidor a la carpeta de la campaña:
   ```sh
   mac$ montaje=<ruta anotada en la fase 4>
   mac$ scp edge-a-usb:"$montaje"/mongod.log results/raw/matriz/<placa>/mongo-mongod.log
   ```
   La variable también se asigna en la Mac: allí no existía.
2. **Detener, limpiar y verificar.** `limpiar.sh` exige el servidor detenido.
   ```sh
   pi$ pkill -TERM -x mongod; while pgrep -x mongod >/dev/null; do sleep 1; done
   pi$ cd /var/tmp/edge-mongo-transfer
   pi$ { bash limpiar.sh "$montaje"; bash verificar_limpieza.sh; vcgencmd get_throttled; } > /dev/shm/limpieza.txt 2>&1
   mac$ scp edge-a-usb:/dev/shm/limpieza.txt results/raw/matriz/<placa>/mongo-limpieza.txt
   pi$ cd / && rm -rf /var/tmp/edge-mongo-transfer
   ```
   **Revisar:** `mongo-limpieza.txt` contiene «Montaje temporal retirado.» y «Sin procesos, paquetes,
   servicios ni puertos de ensayo de MongoDB o PostgreSQL»
   ([registro de la matriz](../results/raw/matriz/edge-a-20261127-v2/mongo-limpieza.txt)). El registro
   de la matriz v2 tiene además la última línea del log y «Transferencia y montaje de MongoDB
   retirados.»: se tomó con otros comandos, que no quedaron registrados.
3. **Cerrar el túnel** de MongoDB con Ctrl+C en su terminal.

### PostgreSQL

Primero se exporta el log del servidor y se cierra el túnel 35432 con Ctrl+C en su terminal:

```sh
mac$ ssh edge-a-usb 'sudo -n cat /var/log/postgresql/postgresql-17-main.log' > results/raw/matriz/<placa>/postgres-servidor.log
pi$ cd /var/tmp/edge-postgres-36 && sudo -n bash limpiar.sh > /dev/shm/limpieza.txt 2>&1
pi$ bash verificar_limpieza.sh >> /dev/shm/limpieza.txt 2>&1; vcgencmd get_throttled >> /dev/shm/limpieza.txt
mac$ scp edge-a-usb:/dev/shm/limpieza.txt results/raw/matriz/<placa>/postgres-limpieza.txt
pi$ cd / && sudo rm -rf /var/tmp/edge-postgres-36
```

`verificar_limpieza.sh` es el de `provision/mongo/` y se copió en la fase 4. `limpiar.sh` borra el
clúster, purga solo los 25 paquetes del lote y compara el inventario con `paquetes-antes.txt`.
**Revisar:** el registro contiene «Sin proceso postgres ni puerto 5432. El inventario de paquetes
coincide.» y después la línea de `verificar_limpieza.sh`
([registro de la matriz](../results/raw/matriz/edge-a-20261127-v2/postgres-limpieza.txt)).

## Fase 8 · Respaldar y consolidar

1. **Respaldo.** El runner escribe en la Mac mientras mide. En la Pi solo quedan `/dev/shm` y los logs
   que ya se exportaron en la fase 7. Se versiona la campaña en un repositorio propio (un *fork* o un
   clon con otro remoto), porque `The-Tito/EDGE-DB` no acepta escrituras externas. La matriz v2 usó una
   rama por celda, `feature/T-09-final-v2-<motor>-<visitas>-<consulta>-c<clientes>`, y un commit
   `data(matriz): registra <motor>-<visitas>-<consulta>-c<clientes> de Raspberry A (6.1)`.

2. **Consolidar y graficar** ([`results/README.md`](../results/README.md)):
   ```sh
   mac$ .venv/bin/python -m runner.consolidar results/raw/matriz/<placa> > results/processed/<placa>.json
   mac$ .venv/bin/python -m runner.graficar results/processed/<placa>.json results/figures/<placa>
   ```
   **Revisar:** `faltantes` vale `0` y cada celda tiene `validas` igual a 5. Con la matriz v2 se comprobó
   así el 2026-11-28.

3. **Reporte de esta campaña.** Con los datos versionados, el reporte se regenera sin la Pi:
   ```sh
   mac$ .venv/bin/python -m report.generar && (cd report && tectonic main.tex)
   ```
   Las tablas y las figuras salen idénticas a las versionadas ([cierre de T-10](bitacora.md)).

## Si algo falla

| Síntoma | Causa y solución | Evidencia |
|---|---|---|
| `ssh edge-a-usb` da `No route to host` y la interfaz de la Mac está inactiva | El enlace USB no renegoció. Encender el hotspot y ejecutar `ssh edge-a 'sudo -n modprobe -r g_ether && sudo -n systemctl restart edge-a-usb.service'` | [Recuperar Ethernet USB](../telemetry/conexion.md#recuperar-ethernet-usb-desde-el-hotspot) |
| Ni el USB ni el hotspot responden | Conectar el monitor por mini-HDMI y el teclado por OTG y entrar por la consola | [`hardware/README.md`](../hardware/README.md#acceso-a-raspberry-a) |
| La Mac no enumera la Pi | El cable va por **PWR IN**, no es de datos o pasa por el cortacorriente HW-05 | [Prueba sin el cortacorriente](../telemetry/conexion.md#prueba-sin-el-cortacorriente) |
| La IP del hotspot cambió | Buscarla de nuevo y actualizar `HostName` del bloque `edge-a`; `HostKeyAlias` conserva la identidad | [`hardware/README.md`](../hardware/README.md#acceso-a-raspberry-a) |
| El asistente de DietPi no avanza | Raíz sin redimensionar ni journal: fase 1, paso 3 | [Bitácora 2026-11-26](bitacora.md) |
| El binario oficial de MongoDB termina con «instrucción ilegal» | El Cortex-A53 es ARMv8.0 y MongoDB ≥ 5.0 exige ARMv8.2-A: usar la build comunitaria 7.0.40 | [ADR-006](decisiones/ADR-006-mongodb.md) |
| El runner sale con 1 por pérdida de telemetría o de SSH | Revisar `oom_kill`, el arranque y el registro del kernel antes de reintentar; la Pi puede haber sufrido un OOM | [OOM de MongoDB](../report/oom-mongodb-verificado.md) |
| La corrida espera la temperatura de inicio | El SoC está por encima de 46 °C: dejar enfriar la placa sin desconectarla | [`final.yaml`](../runner/final.yaml) |
| `limpiar.sh` de PostgreSQL falla al empezar | Exige el hostname `edge-a`, la carpeta `/var/tmp/edge-postgres-36`, exactamente 25 paquetes y `paquetes-antes.txt` | [`limpiar.sh`](../provision/postgres/limpiar.sh) |
| Se perdió un resultado al reiniciar | `/dev/shm` es volátil: copiar antes de reiniciar | [Fase 0](../telemetry/fase0.md) |

## Limitaciones

1. **No se volvió a ensayar en la placa** (D-57). Los pasos marcados como [sin registro] o [propuesta]
   son los menos seguros.
2. **Pasos sin script:** el arranque persistente de `mongod`, la configuración de PostgreSQL por TCP con
   su rol y sus bases, el usuario `edge` y la preparación de DietPi tras el primer arranque. Para una
   repetición con trazabilidad completa deberían convertirse en scripts.
3. **El reporte LaTeX es de esta campaña.** `report/generar.py` tiene escritas las rutas de la matriz
   `edge-a-20261127-v2`, de la validación, de la campaña excluida y de los ensayos de capacidad, presión
   de memoria, OOM y selección del SO. Con una campaña nueva, la fase 8 da el consolidado y las figuras;
   para el reporte habría que generalizar el generador o repetir también esos ensayos.
4. **Scripts atados a la Raspberry A:** `provision/postgres/limpiar.sh` exige el hostname `edge-a` y
   exactamente 25 paquetes. Con otra placa o con otro lote de paquetes hay que ajustarlo.
5. **Versiones que pueden cambiar:** DietPi publica la imagen con un nombre fijo y su actualizador
   instala la versión vigente. PostgreSQL 17.12-0+deb13u1 puede salir de los espejos. Las diferencias se
   registran en el inventario y se declaran.
