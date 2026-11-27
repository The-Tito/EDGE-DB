#!/usr/bin/env bash
# Ejecutar como root en un directorio tmpfs privado con muestreador.sh.
set -eu
[[ $(stat -f -c %T .) == tmpfs && ! -e costo.csv ]]
n=${1:-30}
[[ $n =~ ^[1-9][0-9]*$ ]] || exit 2
set -C
exec 3>costo.csv
echo ventana,uptime_s,total_ticks,idle_iowait_ticks,rss_proceso_kib >&3
inicio=$(date +%s)
for ventana in reposo1 vmstat muestreador reposo2; do
    pid=''
    case $ventana in
        vmstat) vmstat -w 1 "$((n+1))" > vmstat.txt & pid=$! ;;
        muestreador) bash muestreador.sh "$((n+1))" muestras.csv & pid=$! ;;
    esac
    for ((i=0; i<=n; i++)); do
        read -r up _ < /proc/uptime
        read -r _ user nice sys idle wait irq soft steal _ < /proc/stat
        rss=''
        if [[ -n $pid ]]; then
            rss=$(awk '/^VmRSS:/{print $2}' "/proc/$pid/status" 2>/dev/null || true)
        fi
        echo "$ventana,$up,$((user+nice+sys+idle+wait+irq+soft+steal)),$((idle+wait)),$rss" >&3
        if ((i<n)); then sleep 1; fi
    done
    if [[ -n $pid ]]; then wait "$pid"; fi
done
journalctl -k --since "@$inicio" --no-pager -g 'Out of memory|oom-kill|Killed process' > oom.txt || [[ $? == 1 ]]
