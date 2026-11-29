# Etapa 1 · Sistema operativo — análisis y plan

> Estado: **aprobado por el alumno el 2026-11-21** (regla D-18), con las decisiones D-31 a D-35.
> Pasos en `context/plan-implementacion.md` (`sed -n '/### Etapa 1/,/### Etapa 2/p'`). Tarea: T-13
> (`grep -n "### T-13" -A 26 context/plan-implementacion.md`). Decisiones abiertas: **A-02** (SO y
> versión) y **A-03** (ajustes). Supuesto: S2 (512 MB alcanzan).

## Objetivo

Elegir, **con mediciones**, el sistema operativo de la Raspberry y la forma mínima de dejarlo, porque con
512 MB cada megabyte que ocupa el SO en reposo es memoria que no tiene el motor. Al terminar: SO y
versión fijados con el hash de su imagen (A-02), los ajustes que sí aportan (A-03) en un script, y
`protocol/sistema-operativo.md` con la comparación que lo justifica.

## Situación actual

- Paso **1.0 hecho** (PR #9): lector de microSD USB-C, microSD de 32 GB A1, cable con datos, disipador
  metálico. **No hay fuente de pared:** el plan del alumno es alimentar la Pi desde la Mac (D-29).
- **Sin medidor de energía** (DV-02): la etapa no mide consumo; sí voltaje (bandera de bajo voltaje).
- **Red:** hotspot del celular del alumno, en 2.4 GHz (la Pi Zero 2 W no tiene 5 GHz). En iPhone se
  activa «Maximizar compatibilidad»; en Android se elige la banda de 2.4 GHz.

## Análisis

### 1.1 · Candidatos y descartes (investigación documental)

**Criterios de descarte, sin medir** (T-13): 64 bits (MongoDB no existe para ARM de 32 bits), glibc (los
binarios de MongoDB no corren con musl), PostgreSQL en los repositorios, soporte oficial de la Zero 2 W
(firmware, Wi-Fi, `vcgencmd`) y soporte vigente.

Investigación preliminar del 2026-11-21 (se amplía y se cita completa en 1.1):

| Candidato | Versión vigente | Por qué entra | A verificar en 1.1 |
|---|---|---|---|
| **Raspberry Pi OS Lite 64 bits** (referencia) | Imagen de octubre de 2026, Debian 13 «trixie», kernel 6.18 ([descargas oficiales](https://www.raspberrypi.com/software/operating-systems/), [nota](https://en.linuxadictos.com/Raspberry-Pi-OS-is-updated-in-October-with-Debian-13-and-Linux-6.18.html)) | SO del fabricante: firmware, `vcgencmd` y arranque garantizados; es contra lo que se compara todo | Versión de PostgreSQL en los repositorios de Debian 13 |
| **DietPi 64 bits** | Basada en Debian 13 | La opción mínima: en una prueba publicada usó 109 MiB en reposo contra 176 MiB de Raspberry Pi OS Lite, 38 % menos ([peppe8o](https://peppe8o.com/install-dietpi-raspberry-pi/); la prueba no dice en qué placa, así que hay que medirlo en la Zero 2 W). Misma base Debian que la referencia: la diferencia medida será de configuración, no de paquetes | Si `vcgencmd` funciona igual; cómo se fija la versión (se actualiza sola) |
| **Ubuntu Server 26.04 LTS arm64** | 26.04.1 LTS, con soporte estándar para la Zero 2 W ([matriz de Ubuntu](https://ubuntu.com/hardware/docs/boards/how-to/ubuntu_supported/raspberry-pi/)) | **Otra distribución con soporte oficial**, con una pila distinta (`cloud-init`, `snapd`, su propio kernel): mide cuánto cuesta un SO de servidor de uso general. Una guía reporta ~345 MB en reposo ([DEV](https://dev.to/dev_neil_a/how-to-install-ubuntu-2604-server-on-a-raspberry-pi-1dng), sin verificar): si se confirma, dejaría poco para el motor | Memoria real en reposo; peso de `snapd` y `cloud-init` |

**Corrección al plan:** T-13 justificaba Ubuntu porque «los binarios oficiales de MongoDB están pensados
para Ubuntu». Eso solo vale para Ubuntu 18.04 y 20.04, que ya no tienen soporte estándar; Ubuntu 26.04
tiene el mismo problema de OpenSSL que Debian (ver abajo). Ubuntu se queda por otra razón: es la
alternativa oficial con una pila distinta.

**Considerados y descartados con argumento** (se documentan en 1.1):

| Opción | Por qué no |
|---|---|
| Debian oficial para Raspberry | Sus imágenes arm64 están documentadas para Pi 3, 4 y 5, no para la Zero 2 W, y hay un reporte de que no arrancan en ella ([wiki de Debian](https://wiki.debian.org/RaspberryPiImages), [foro Devuan](https://dev1galaxy.org/viewtopic.php?id=6565)) |
| Arch Linux ARM | Tiene imagen para la Zero 2 ([archlinuxarm.org](https://archlinuxarm.org/platforms/armv8/broadcom/raspberry-pi-zero-2)), pero es *rolling release*: no hay una versión fija que se pueda repetir en la tarjeta B ni reproducir después (playbook §14: «fijar versión») |
| Armbian | Tiene página para la Zero 2 W ([armbian.com](https://armbian.com/boards/raspberrypizero2w)), pero es otra variante basada en Debian o Ubuntu: aportaría poco frente a DietPi, y no verificamos su nivel de soporte para esta placa |
| Kernel de 64 bits con programas de 32 bits | Ahorra memoria ([T. Kaiser](https://github.com/ThomasKaiser/Knowledge/blob/master/articles/Quick_Review_of_RPi_Zero_2_W.md)), pero MongoDB para ARM necesita programas de 64 bits |
| Ubuntu 20.04 (para MongoDB 4.4) | Sin soporte estándar vigente |

**Descartados sin medir, con argumento y fuente:** escritorio gráfico (D-14: el entorno gráfico ocupa
memoria que el experimento necesita), Alpine (musl), cualquier sistema de 32 bits.

**Dos criterios nuevos que salen del análisis** (se investigan en 1.1, no deciden aquí A-04 ni A-06):

1. **Compatibilidad con MongoDB (confirmado en la investigación preliminar).** Los paquetes de MongoDB
   4.4, la única serie oficial que puede correr en el Cortex-A53 (`context/analisis-inicial.md` §5.1),
   dependen de `libssl1.1`; Debian 12+ y Ubuntu 22.04+ traen OpenSSL 3 y no la incluyen
   ([MongoDB SERVER-86032](https://jira.mongodb.org/browse/SERVER-86032),
   [foro de MongoDB](https://mongodb.com/community/forums/t/error-while-installing-mongodb-on-a-raspberry-pi-4-using-ubuntu-22-04/206490)).
   **Afecta igual a los tres candidatos**, así que no los distingue; pero es un riesgo alto para la etapa 3
   (S1, A-06): las salidas que se mencionan son instalar `libssl1.1` a mano, usar un SO viejo o compilar,
   y cada una tiene costo. Se analiza en la etapa 3; no se elige el SO a favor de un motor.
2. **Ethernet por USB.** El plan del alumno (una sola conexión con la Mac para datos y alimentación,
   D-29) requiere el «modo gadget» del puerto USB. Se documenta qué tan fácil es activarlo en cada
   candidato.

### 1.2 · Protocolo de medición en reposo

Para que la comparación sea justa, todo debe ser igual salvo el SO:

| Condición | Propuesta |
|---|---|
| Tarjeta y almacenamiento | Raspberry A, la misma microSD regrabada por candidato, con el disipador puesto |
| Alimentación | La misma para los tres (la Mac, D-29), registrada |
| Conexión durante la medición | **Wi-Fi** (hotspot del celular, 2.4 GHz) para los tres candidatos (D-31) |
| Estado «en reposo» | Segundo arranque (el primero hace la configuración inicial: expandir la partición, `cloud-init`), sin actualizar paquetes, sin nada instalado por nosotros |
| Duración y muestreo | 10 min por arranque, una lectura cada 5 s, guardada en la RAM de la Pi y copiada a la Mac al final (así la medición no escribe en la microSD ni depende de la red) |
| Repeticiones | **3 arranques de 10 min** por candidato (D-32) |
| Qué se lee | `free` y `/proc/meminfo` (memoria disponible), `vmstat` (CPU, swap), procesos y servicios activos, `systemd-analyze` (arranque), `df` (disco), `vcgencmd` (temperatura, frecuencia, banderas de bajo voltaje y throttling), versiones de kernel, glibc, OpenSSL y PostgreSQL disponible |
| Ambiente | Temperatura ambiente anotada; misma ubicación |

El script `provision/medir_reposo.sh` se revisa con el alumno **antes** de usarlo. Su propio costo se
declara (lee archivos de `/proc` con herramientas que ya trae el SO; no instala nada).

### 1.3 a 1.4 · Medir, comparar y decidir A-02

Un candidato por grabación. Antes de regrabar, todo lo medido se copia a la Mac
(`results/raw/analisis/so/<candidato>/`) junto con el hash de la imagen. La tabla de 1.4 compara memoria
disponible, servicios, CPU en reposo, arranque, disco, temperatura, versiones, soporte, MongoDB y
Ethernet por USB. Recomendación → **decisión del alumno** → ADR.

Lo medido aquí **no es un resultado del benchmark**: es evidencia de una decisión (plan §3, principio 3).

### 1.5 a 1.6 · Ajustes (A-03)

Lista de ajustes posibles: servicios innecesarios (Bluetooth, `avahi`, actualizaciones automáticas,
`snapd` si es Ubuntu), memoria de la GPU, ahorro de energía del Wi-Fi, swap (en microSD, zram o ninguna)
y `journald` en RAM. Para cada uno: qué hace, riesgo y si puede favorecer a un motor. Se aplican **uno por
uno**, midiendo antes y después con el protocolo 1.2, y se conservan solo los que aportan. Se aplican
igual a ambas tarjetas y ambos motores. Una imagen a medida (`pi-gen`) solo si el alumno lo decide.

## Riesgos

- **Alimentación desde la Mac:** si el voltaje cae, la medición no vale. En reposo el consumo es bajo,
  pero se lee la bandera de bajo voltaje en cada arranque; si aparece, se repite con otra conexión.
- **Ruido del primer arranque:** `cloud-init` en Ubuntu o el instalador de DietPi trabajan después de
  arrancar. Por eso se mide en el segundo arranque y se registran los procesos activos.
- **Medir cambia lo medido:** cada sesión SSH ocupa memoria. Se mide con el registro en la Pi y una sola
  sesión al final para copiar.
- **Desgaste y pérdida de datos de la microSD:** regrabar tres veces es normal, pero antes de cada
  regrabación se copia todo a la Mac.
- **Versiones que cambian:** DietPi y Raspberry Pi OS publican imágenes nuevas; se registra la versión
  exacta y el hash de cada imagen usada.

## Plan breve

| # | Paso | Rama | Commits (uno por implementación) |
|---|---|---|---|
| 1 | Aprobar este análisis | `feature/T-13-etapa-1` | `docs(context)`: este archivo y el grafo |
| 2 | 1.1 investigación documental | `feature/T-13-investigacion-so` | `docs(protocol)`: `sistema-operativo.md` §Candidatos y §Descartes con fuentes |
| 3 | 1.2 protocolo y script de medición | `feature/T-13-protocolo-reposo` | `docs`: protocolo · `feat(provision)`: `medir_reposo.sh` (revisado antes de usarse) |
| 4 | 1.3 medir los tres candidatos (con el alumno, en la Pi) | `feature/T-13-medicion-so` | un `data(results)` por candidato |
| 5 | 1.4 comparar y decidir A-02 | misma rama | `docs(protocol)`: comparación · ADR-005 |
| 6 | 1.5–1.6 ajustes A-03 | `feature/T-13-ajustes` | `docs`: análisis · `feat(provision)`: `ajustes_so.sh` · `data(results)` · ADR-006 |

## Decisiones del alumno (2026-11-21)

| ID | Decisión |
|---|---|
| D-31 | Conexión por **Wi-Fi** (hotspot del celular en 2.4 GHz) durante las mediciones de la etapa 1, igual para los tres candidatos; la alimentación es la Mac. El Ethernet por USB se documenta en 1.1 y se prueba en la etapa 2 (A-04) |
| D-32 | **3 arranques de 10 min** por candidato |

| D-33 | Candidatos: **Raspberry Pi OS Lite 64**, **DietPi 64** y **Ubuntu Server 26.04 LTS** (este último por ser la alternativa oficial con otra pila, no por MongoDB); descartados con argumento: Debian oficial, Arch Linux ARM, Armbian, kernel de 64 bits con programas de 32 bits y Ubuntu 20.04 |
| D-34 | Alimentación por «PWR IN» durante la etapa 1 (solo energía) |
| D-35 | Temperatura ambiente no medida (sin instrumento); misma franja horaria para los tres candidatos |

## Criterios de cierre de la etapa

- [ ] `protocol/sistema-operativo.md` con descartes y candidatos (§1–§5, paso 1.1), protocolo (§6, paso 1.2) y comparación.
- [ ] Tres candidatos medidos con el mismo protocolo; datos y hashes en `results/raw/analisis/so/`.
- [ ] A-02 decidida por el alumno, con ADR, y la versión e imagen fijadas.
- [ ] A-03 decidida: ajustes medidos uno por uno, script `provision/ajustes_so.sh` y ADR.
- [ ] S2 actualizado con la memoria disponible del SO elegido; grafo y registro de decisiones al día.
- [ ] Bitácora con la confirmación del alumno, preguntas «Para defender» y registro de IA.
