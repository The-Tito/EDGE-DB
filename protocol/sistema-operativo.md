# Sistema operativo de la Raspberry Pi Zero 2 W

Selección del sistema operativo (T-13, etapa 1). El playbook §14 pide «seleccionar una distribución
compatible y fijar versión en ambas tarjetas»; con 512 MB, lo que consume el SO en reposo es memoria que
no tiene el motor, así que la elección se **mide** (`context/etapas/etapa-1.md`).

| Sección | Paso | Estado |
|---|---|---|
| Criterios, descartes y candidatos | 1.1 | Este documento, 2026-11-21 |
| Protocolo de medición en reposo | 1.2 | §6, 2026-11-21 |
| Comparación y decisión (A-02) | 1.3–1.4 | Pendiente |
| Ajustes (A-03) | 1.5–1.6 | Pendiente |

**Origen de cada dato:** (Of) documentación oficial del proyecto · (Sec) fuente secundaria (blog, guía,
foro) · (Pi) se verifica en la tarjeta en el paso 1.3 con el comando indicado. Ninguna cifra de consumo
de esta sección es una medición nuestra.

## 1. Criterios de descarte (sin medir)

| Criterio | Por qué |
|---|---|
| 64 bits (aarch64) en los programas, no solo en el kernel | MongoDB para ARM solo existe para 64 bits |
| glibc | Los binarios de MongoDB no corren con musl |
| PostgreSQL en los repositorios | Instalación nativa y reproducible del segundo motor (ADR-002) |
| Soporte oficial de la Zero 2 W | Firmware, Wi-Fi y `vcgencmd` (temperatura, frecuencia, banderas de bajo voltaje y throttling: playbook §8 y §11) |
| Versión fija y soporte vigente | Instalar exactamente lo mismo en la tarjeta B y reproducirlo después (§14) |
| Sin entorno gráfico | Ocupa memoria que el experimento necesita (D-14) |

## 2. Descartados, con argumento

| Opción | Criterio que no cumple | Fuente |
|---|---|---|
| Cualquier SO con escritorio gráfico | Sin entorno gráfico (D-14, decisión del alumno) | — |
| Alpine Linux | Usa musl, no glibc | — |
| SO de 32 bits | Sin MongoDB para 32 bits en ARM | — |
| Kernel de 64 bits con programas de 32 bits | Ahorra memoria, pero MongoDB necesita programas de 64 bits | [T. Kaiser, revisión de la Zero 2 W](https://github.com/ThomasKaiser/Knowledge/blob/master/articles/Quick_Review_of_RPi_Zero_2_W.md) (Sec) |
| Debian oficial para Raspberry | Imágenes arm64 documentadas para Pi 3, 4 y 5, no para la Zero 2 W; un reporte de que no arranca en ella | [Wiki de Debian](https://wiki.debian.org/RaspberryPiImages) (Of), [foro Devuan](https://dev1galaxy.org/viewtopic.php?id=6565) (Sec) |
| Arch Linux ARM | *Rolling release*: no hay versión fija que repetir en la tarjeta B | [archlinuxarm.org](https://archlinuxarm.org/platforms/armv8/broadcom/raspberry-pi-zero-2) (Of) |
| Armbian | Otra variante de Debian o Ubuntu; aporta poco frente a DietPi y no verificamos su nivel de soporte para la Zero 2 W | [armbian.com](https://armbian.com/boards/raspberrypizero2w) (Of) |
| Ubuntu 20.04 (por MongoDB 4.4) | Sin soporte estándar vigente | — |

## 3. Candidatos (D-33)

| Dato | Raspberry Pi OS Lite 64 bits | DietPi 64 bits | Ubuntu Server 26.04 LTS |
|---|---|---|---|
| Papel en la comparación | Referencia del fabricante | La mínima | Otra distribución oficial, con otra pila |
| Imagen | Lite arm64 de octubre de 2026 (525 MB de descarga) ([descargas](https://www.raspberrypi.com/software/operating-systems/)) (Of) | `DietPi_RPi234-ARMv8-Trixie`, la recomendada para la Zero 2 W ([hardware soportado](https://dietpi.com/docs/hardware/), [índice](https://dietpi.com/downloads/images/)) (Of) | Preinstalada arm64+raspi, 26.04.1 LTS ([releases](https://cdimage.ubuntu.com/ubuntu/releases/resolute/release/)) (Of) |
| Base | Debian 13 «trixie» | Debian 13 «trixie»; DietPi v10.8 (2026-10-21) ([notas](https://dietpi.com/docs/releases/v10_8/)) (Of) | Ubuntu 26.04 |
| Kernel | 6.18 ([nota](https://en.linuxadictos.com/Raspberry-Pi-OS-is-updated-in-October-with-Debian-13-and-Linux-6.18.html)) (Sec) | El de Raspberry Pi (Pi: `uname -r`) | 7.0 ([computingforgeeks](https://computingforgeeks.com/ubuntu-2604-lts-features/)) (Sec) |
| PostgreSQL en los repos | 17 (17.11 en `trixie-security`) ([tracker de Debian](https://tracker.debian.org/media/packages/p/postgresql-17/changelog-17.11-0deb13u1)) (Of) | 17, los mismos repos de Debian 13 | 18 ([LinuxConfig](https://linuxconfig.org/how-to-install-and-configure-postgresql-on-ubuntu-26-04)) (Sec) |
| glibc | 2.41 (Sec) | 2.41 | 2.43 (Sec) |
| OpenSSL | 3.5 (Sec) | 3.5 | 3.5 (Sec) |
| `vcgencmd` | Incluido (Of) | Probable, porque usa los paquetes de Raspberry Pi (Pi: `vcgencmd version`) | Paquete `libraspberrypi-bin`, presente en imágenes recientes ([manifiesto 2024](https://cdimage.ubuntu.com/ubuntu-server/daily-preinstalled/20241203/plucky-preinstalled-server-arm64+raspi.manifest)) (Of; Pi: confirmar en 26.04) |
| Configuración sin pantalla | Raspberry Pi Imager 2.0 o posterior (usa `cloud-init` en trixie) (Sec) | Editar `dietpi.txt` y `dietpi-wifi.txt` en la partición de arranque (Of) | `cloud-init`: archivos `user-data` y `network-config` en la partición de arranque ([Ubuntu](https://documentation.ubuntu.com/hardware-support/boards/how-to/special_hardware/headless-usage/)) (Of) |
| Ethernet por USB (A-04) | Paquete `rpi-usb-gadget` incluido desde las imágenes del 2025-10-20; casilla en Imager 2.0; la Zero 2 W está soportada ([blog oficial](https://www.raspberrypi.com/news/usb-gadget-mode-in-raspberry-pi-os-ssh-over-usb/), [README](https://github.com/raspberrypi/rpi-usb-gadget/blob/pios/trixie/README.md)) (Of) | Sin documentación encontrada; probablemente instalable desde el repositorio de Raspberry Pi (Pi) | Manual: `dtoverlay=dwc2` y el módulo `g_ether`; `rpi-usb-gadget` no confirmado en Ubuntu (Sec) |
| Fijar la versión | Imagen con fecha y hash | Imagen con hash y autoactualización inicial por defecto (D-38). Registrar la versión final en la Pi con `cat /boot/dietpi/.version` | Imagen 26.04.1 con hash; sin actualizar paquetes antes de medir |
| Memoria en reposo reportada por terceros | 176 MiB (Sec, placa no indicada) | 109 MiB (Sec, placa no indicada) ([peppe8o](https://peppe8o.com/install-dietpi-raspberry-pi/)) | ~345 MB (Sec, Zero 2 W) ([DEV](https://dev.to/dev_neil_a/how-to-install-ubuntu-2604-server-on-a-raspberry-pi-1dng)) |

El micro-USB que se usa para el Ethernet por USB es el **más cercano al HDMI** (etiqueta «USB»), no
«PWR IN» ([blog oficial](https://www.raspberrypi.com/news/usb-gadget-mode-in-raspberry-pi-os-ssh-over-usb/)).
Coincide con `hardware/inventario.md` HW-09.

## 4. MongoDB y el sistema operativo (para la etapa 3)

Los paquetes de MongoDB 4.4, la única serie oficial que puede correr en el Cortex-A53
(`context/analisis-inicial.md` §5.1), dependen de `libssl1.1`. Debian 12 en adelante y Ubuntu 22.04 en
adelante traen OpenSSL 3 y no la incluyen ([MongoDB SERVER-86032](https://jira.mongodb.org/browse/SERVER-86032),
[foro de MongoDB](https://mongodb.com/community/forums/t/error-while-installing-mongodb-on-a-raspberry-pi-4-using-ubuntu-22-04/206490)).

- **Afecta igual a los tres candidatos** (los tres traen OpenSSL 3.5), así que no los distingue y no
  entra en la decisión de A-02.
- Para la etapa 3 (S1, A-06) quedan, según los foros, tres salidas con costo: instalar `libssl1.1` de una
  versión anterior a mano, compilar MongoDB o declararlo no viable (playbook §7). Usar un contenedor no es
  opción en la Pi (ADR-002).

## 5. A verificar en la Pi (paso 1.3)

| Dato | Comando |
|---|---|
| Arquitectura de los programas | `dpkg --print-architecture` (debe decir `arm64`) |
| Kernel | `uname -r` |
| glibc | `ldd --version \| head -1` |
| OpenSSL | `openssl version` |
| PostgreSQL disponible | `apt-cache policy postgresql` |
| `vcgencmd` | `vcgencmd version && vcgencmd get_throttled` |
| Versión de DietPi | `cat /boot/dietpi/.version` |
| Hash de la imagen | `shasum -a 256 <imagen>` en la Mac, antes de grabar |

## 6. Protocolo de medición en reposo (paso 1.2)

Objetivo: medir cuánto ocupa cada sistema operativo **tal como viene**, en las mismas condiciones, para
compararlos (A-02). Los ajustes se miden después (1.5–1.6). Lo medido aquí es evidencia de una decisión,
no un resultado del benchmark (`context/plan-implementacion.md` §3, principio 3).

### 6.1 Condiciones fijas (iguales para los tres candidatos)

| Condición | Valor |
|---|---|
| Tarjeta | Raspberry A con la carcasa disipadora cerrada (HW-01, HW-02), en la misma ubicación |
| Almacenamiento | La misma microSD (HW-03), regrabada por candidato |
| Alimentación | Mac → adaptador HW-06 (USB-A) → cable HW-04 → micro-USB **«PWR IN»**: solo alimentación, para que el puerto de datos no intervenga en esta etapa (D-34). Sin el cable con interruptor (HW-05) |
| Red | Wi-Fi del hotspot del celular en 2.4 GHz (D-31); la Mac en la misma red |
| Configuración inicial | Hostname `edge-a`, usuario `edge`, acceso por llave SSH dedicada (`~/.ssh/edge_db` en la Mac; nunca en el repositorio), zona horaria `America/Mexico_City`, sin contraseña de Wi-Fi en el repositorio |
| Estado medido | Configuración inicial terminada, incluida la autoactualización de DietPi. Medir los **arranques 2, 3 y 4** sin instalar paquetes ni actualizar manualmente |
| Medición | `provision/medir_reposo.sh`: espera a que systemd termine el arranque, 60 s de estabilización, 10 min con una muestra cada 5 s (D-32: 3 arranques por candidato) |
| Ambiente | Temperatura ambiente **no medida** por falta de instrumento (D-35). Medir en una sesión si es posible; si se reparte, usar la misma franja horaria cada día (D-38). Anotar la hora de cada arranque y registrar la temperatura del SoC |

### 6.2 Procedimiento por candidato

Orden (D-38): Raspberry Pi OS Lite, DietPi y Ubuntu.

1. **Imagen:** descargar, calcular `shasum -a 256 <imagen>` en la Mac, compararlo con el publicado y anotar
   nombre, URL, fecha y hash en `results/raw/analisis/so/<candidato>/imagen.txt`.
2. **Grabar** con Raspberry Pi Imager (anotar su versión) aplicando la configuración de 6.1. En DietPi, la
   configuración va en `dietpi.txt` y `dietpi-wifi.txt` de la partición de arranque. Mantener la
   autoactualización inicial por defecto (D-38).
3. **Primer arranque:** esperar a que termine la configuración inicial, incluida la autoactualización de
   DietPi. Anotar la versión final del SO; en DietPi, usar `cat /boot/dietpi/.version`.
4. **Encontrar la Pi:** `ping edge-a.local` (funciona si el SO trae mDNS); si no, buscar su IP en la red
   del hotspot con `arp -a` desde la Mac. Anotar la IP.
5. **Solo la primera vez (prueba del script):** correrlo 20 s con `ESTABILIZACION=5` y revisar que
   `muestras.csv` tenga filas y `estatico.txt` sus secciones. Hacerlo al terminar la configuración
   inicial, antes de reiniciar para la primera medición. Esa salida es de prueba.
6. **Arranques medidos (N = 1, 2, 3):**
   1. `sudo reboot` y esperar a que responda SSH. La primera medición comienza con el primer
      reinicio manual tras la configuración inicial.
   2. `scp provision/medir_reposo.sh edge@<ip>:/dev/shm/`
   3. `ssh edge@<ip> 'sudo setsid bash /dev/shm/medir_reposo.sh <candidato> N </dev/null >/dev/null 2>&1 &'`
      y **salir de inmediato** (la sesión SSH ocupa memoria).
   4. Esperar al menos 12 min sin conectarse; anotar la hora de inicio.
   5. `scp -r edge@<ip>:/dev/shm/medir_reposo/<candidato>-arranqueN results/raw/analisis/so/<candidato>/`
      y verificar que existe el archivo `listo`. **Copiar antes de reiniciar:** `/dev/shm` se borra.
      Si una actualización de DietPi coincidió con la medición, documentar la causa, conservar esa
      corrida aparte y repetirla una vez que termine la actualización (D-38).
7. **Después del arranque 3:** `sudo apt-get update && apt-cache policy postgresql` y guardar la salida en
   `results/raw/analisis/so/<candidato>/postgresql.txt` (antes de esto las listas de paquetes pueden estar
   vacías; se hace al final para no alterar las mediciones).
8. Con todo copiado y revisado, regrabar la microSD con el siguiente candidato.

### 6.3 Qué produce cada arranque

| Archivo | Contenido |
|---|---|
| `estatico.txt` | Modelo, número de serie, SO, kernel, arquitectura, glibc, OpenSSL, PostgreSQL disponible, tiempo de arranque, servicios y timers activos, swap, zram, disco, reloj, red, `vcgencmd` (versión, reparto de memoria ARM/GPU, banderas), errores de `dmesg` |
| `muestras.csv` | Cada 5 s: memoria (total, disponible, libre, buffers, caché, swap), contadores de CPU, carga, hilos, temperatura, frecuencia y banderas de throttling |
| `meminfo_*.txt`, `procesos_*.txt` | `/proc/meminfo` y procesos ordenados por memoria, al inicio y al final |
| `throttled_fin.txt`, `errores.log`, `listo` | Banderas al final, errores del script y hora de término |

### 6.4 Cómo se comparará (1.4)

Por candidato y arranque: mediana y rango de la memoria disponible, porcentaje de CPU en reposo
(diferencias de los contadores entre muestras), servicios activos, tiempo de arranque, disco ocupado,
temperatura media y cualquier bandera de bajo voltaje o throttling. Si un arranque muestra bajo voltaje,
se repite. Los tres arranques permiten ver si la diferencia entre sistemas es mayor que la variación de
un mismo sistema (D-32).

### 6.5 Costo propio de la medición

El script lee `/proc` y `/sys` con funciones internas de bash y crea dos procesos por muestra
(`vcgencmd` y `sleep`); sus archivos van a RAM (`/dev/shm`, del orden de decenas de KB por arranque). No usa
la red ni la microSD mientras mide. Se declara en el reporte.
