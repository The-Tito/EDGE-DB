#!/usr/bin/env bash
# Mide el sistema operativo en reposo (paso 1.2, T-13; protocol/sistema-operativo.md §6).
# Corre EN LA PI y guarda todo en RAM (/dev/shm): no escribe en la microSD ni usa la red mientras mide.
#
# Uso (en la Pi): sudo setsid bash medir_reposo.sh <candidato> <arranque> [segundos] [intervalo] &
#   candidato: rpios | dietpi | ubuntu    arranque: 1, 2 o 3 (D-32)
#   segundos: duración de la medición (600)    intervalo: segundos entre muestras (5)
# Resultado: /dev/shm/medir_reposo/<candidato>-arranque<N>/ (la Mac lo copia con scp al terminar).
#
# Costo propio por muestra: lee /proc y /sys con funciones internas de bash (sin crear procesos) y
# crea solo dos procesos: vcgencmd (banderas de throttling) y sleep. Se declara en el reporte.
set -euo pipefail

CANDIDATO=${1:?"candidato: rpios | dietpi | ubuntu"}
ARRANQUE=${2:?"arranque medido: 1, 2 o 3"}
DURACION=${3:-600}
INTERVALO=${4:-5}
ESTABILIZACION=${ESTABILIZACION:-60} # segundos de espera tras el arranque (deja cerrar la sesión SSH)

case "$CANDIDATO" in
    rpios | dietpi | ubuntu) ;;
    *) echo "candidato no válido: $CANDIDATO" >&2; exit 2 ;;
esac
if [[ $EUID -ne 0 ]]; then
    echo "ejecutar con sudo: dmesg y vcgencmd lo requieren" >&2
    exit 2
fi

DESTINO="/dev/shm/medir_reposo/${CANDIDATO}-arranque${ARRANQUE}"
mkdir -p "$DESTINO"
exec 2>>"$DESTINO/errores.log"

tiene_vcgencmd() { command -v vcgencmd >/dev/null; }

# 1. Esperar a que systemd termine el arranque (running o degraded) y luego estabilizar.
estado=$(systemctl is-system-running --wait || true)
date -u +%Y-%m-%dT%H:%M:%SZ >"$DESTINO/inicio_espera.txt"
sleep "$ESTABILIZACION"

# 2. Datos fijos del sistema, una vez. Cada comando es tolerante (|| true): si a un SO le falta una
#    herramienta, se anota y la medición sigue.
{
    echo "## fecha_utc"; date -u +%Y-%m-%dT%H:%M:%SZ
    echo "## estado_systemd"; echo "$estado"
    echo "## modelo"; tr -d '\0' </proc/device-tree/model || true; echo
    echo "## serie"; grep -m1 '^Serial' /proc/cpuinfo || true
    echo "## os_release"; cat /etc/os-release || true
    echo "## dietpi_version"; cat /boot/dietpi/.version 2>/dev/null || echo "no aplica"
    echo "## kernel"; uname -a || true
    echo "## arquitectura"; dpkg --print-architecture || true
    echo "## glibc"; ldd --version | head -1 || true
    echo "## openssl"; openssl version || echo "no instalado"
    echo "## postgresql_disponible"; apt-cache policy postgresql || true
    echo "## arranque"; systemd-analyze || true
    echo "## arranque_por_unidad"; systemd-analyze blame | head -20 || true
    echo "## servicios_activos"; systemctl list-units --type=service --state=running --no-legend --plain || true
    echo "## timers"; systemctl list-timers --all --no-legend || true
    echo "## swap"; cat /proc/swaps || true
    echo "## zram"; compgen -G '/sys/block/zram*' || echo "sin zram"
    echo "## disco"; df -h / || true
    echo "## cmdline"; cat /proc/cmdline || true
    echo "## reloj"; timedatectl || true
    echo "## red"; ip -brief address || true
    if tiene_vcgencmd; then
        echo "## vcgencmd_version"; vcgencmd version || true
        echo "## memoria_arm_gpu"; vcgencmd get_mem arm || true; vcgencmd get_mem gpu || true
        echo "## throttled_inicio"; vcgencmd get_throttled || true
    else
        echo "## vcgencmd"; echo "no disponible"
    fi
    echo "## dmesg_errores_avisos"; dmesg --level=err,warn | tail -50 || true
} >"$DESTINO/estatico.txt"

cp /proc/meminfo "$DESTINO/meminfo_inicio.txt"
ps -eo pid,rss,vsz,pcpu,comm --sort=-rss >"$DESTINO/procesos_inicio.txt" || true

# 3. Muestras cada INTERVALO segundos durante DURACION segundos.
#    CPU: contadores acumulados de /proc/stat (el porcentaje se calcula en la Mac con la diferencia
#    entre muestras). Memoria en kB de /proc/meminfo. Temperatura en miligrados Celsius.
MUESTRAS="$DESTINO/muestras.csv"
echo "epoch,uptime_s,mem_total_kb,mem_disponible_kb,mem_libre_kb,buffers_kb,cache_kb,swap_total_kb,swap_libre_kb,cpu_user,cpu_nice,cpu_system,cpu_idle,cpu_iowait,cpu_irq,cpu_softirq,cpu_steal,carga_1min,hilos_ejecutando,hilos_total,temp_mc,freq_khz,throttled" >"$MUESTRAS"

FREQ_ARCHIVO=/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq
fin=$((SECONDS + DURACION))
while ((SECONDS < fin)); do
    mt="" md="" ml="" bu="" ca="" st="" sl=""
    while IFS=': ' read -r clave valor _; do
        case "$clave" in
            MemTotal) mt=$valor ;;
            MemAvailable) md=$valor ;;
            MemFree) ml=$valor ;;
            Buffers) bu=$valor ;;
            Cached) ca=$valor ;;
            SwapTotal) st=$valor ;;
            SwapFree) sl=$valor ;;
        esac
    done </proc/meminfo
    read -r _ c_user c_nice c_system c_idle c_iowait c_irq c_softirq c_steal _ </proc/stat
    read -r carga1 _ _ hilos _ </proc/loadavg
    read -r uptime_s _ </proc/uptime
    temp_mc=""
    read -r temp_mc </sys/class/thermal/thermal_zone0/temp || true
    freq_khz=""
    if [[ -r $FREQ_ARCHIVO ]]; then read -r freq_khz <"$FREQ_ARCHIVO"; fi
    throttled=""
    if tiene_vcgencmd; then
        throttled=$(vcgencmd get_throttled || true)
        throttled=${throttled#*=}
    fi
    echo "$EPOCHREALTIME,$uptime_s,$mt,$md,$ml,$bu,$ca,$st,$sl,$c_user,$c_nice,$c_system,$c_idle,$c_iowait,$c_irq,$c_softirq,$c_steal,$carga1,${hilos%/*},${hilos#*/},$temp_mc,$freq_khz,$throttled" >>"$MUESTRAS"
    sleep "$INTERVALO"
done

# 4. Cierre: estado final y marca de terminado.
cp /proc/meminfo "$DESTINO/meminfo_fin.txt"
ps -eo pid,rss,vsz,pcpu,comm --sort=-rss >"$DESTINO/procesos_fin.txt" || true
if tiene_vcgencmd; then vcgencmd get_throttled >"$DESTINO/throttled_fin.txt"; fi
date -u +%Y-%m-%dT%H:%M:%SZ >"$DESTINO/listo"
