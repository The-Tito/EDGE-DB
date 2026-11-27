#!/usr/bin/env bash
# Ejecutar como root en Raspberry A, desde el directorio del ensayo.
set -euo pipefail

[[ $(hostname) == edge-a && $EUID == 0 ]]
[[ $(pwd -P) == /var/tmp/edge-postgres-36 ]]
[[ "$(pg_lsclusters -h | awk '{print $1, $2, $3}')" == '17 main 5432' ]]

muestras=$(mktemp -d /dev/shm/edge-postgres-36.XXXXXXXX)
finalizar() {
    cp -a "$muestras/." .
    rmdir -- "$muestras" 2>/dev/null || rm -f -- "$muestras/"{reposo,q1,q2}.csv
    rmdir -- "$muestras" 2>/dev/null || :
    pg_ctlcluster 17 main stop
}
trap finalizar EXIT

psql_pi() {
    runuser -u postgres -- psql -X -v ON_ERROR_STOP=1 -h /var/run/postgresql "$@"
}

pss() {
    local fase=$1
    local pid
    while read -r pid; do
        awk -v pid="$pid" '$1 == "Pss:" { print pid, $2 }' "/proc/$pid/smaps_rollup"
    done < <(pgrep -x postgres) > "pss-$fase.txt"
}

install -m 644 factibilidad.conf /etc/postgresql/17/main/conf.d/edge-factibilidad.conf
pg_ctlcluster 17 main restart
pg_lsclusters
psql_pi -At -c 'SELECT version()'
psql_pi -At -c "SELECT name, setting, unit FROM pg_settings WHERE sourcefile LIKE '%/edge-factibilidad.conf' ORDER BY name"
psql_pi -c 'CREATE DATABASE edge_factibilidad'
psql_pi -d edge_factibilidad -f - < sondas.sql
psql_pi -d edge_factibilidad -f - < validar-sondas.sql
pg_ctlcluster 17 main restart
printf '%s\n' 'Validación después del reinicio'
psql_pi -d edge_factibilidad -f - < validar-sondas.sql

pss reposo
bash muestreador.sh 121 "$muestras/reposo.csv" postgres

for fase in q1 q2; do
    case $fase in
        q1) orden='anio, farmaco';;
        q2) orden='imc DESC NULLS LAST, id';;
    esac
    consulta="SELECT * FROM $fase ORDER BY $orden"
    printf '%s inicio %s\n' "$fase" "$(cut -d ' ' -f1 /proc/uptime)"
    bash muestreador.sh 15 "$muestras/$fase.csv" postgres &
    muestreador=$!
    {
        for ((i=0; i<72; i++)); do
            printf '%s;\nSELECT pg_sleep(0.25);\n' "$consulta"
        done
    } | psql_pi -d edge_factibilidad -At > "$fase-salida.txt" &
    cliente=$!
    sleep 5
    pss "$fase"
    wait "$cliente"
    wait "$muestreador"
    printf '%s fin %s\n' "$fase" "$(cut -d ' ' -f1 /proc/uptime)"
    psql_pi -d edge_factibilidad -c "EXPLAIN (ANALYZE, BUFFERS, SETTINGS) $consulta" > "$fase-plan.txt"
done
