#!/usr/bin/env bash
# Comprueba las condiciones para usar un motor a la vez.
set -euo pipefail

if pgrep -ax mongod || pgrep -ax mongos || pgrep -ax postgres; then
    printf 'Hay procesos de base de datos activos.\n' >&2
    exit 1
fi

paquetes=$(dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n')
if awk '$1 == "ii" && $2 ~ /^(mongodb|mongod|postgresql)/ {
    print
    encontrado = 1
} END { exit !encontrado }' <<< "$paquetes"; then
    printf 'Hay paquetes de base de datos instalados.\n' >&2
    exit 1
fi

puertos=$(ss -H -lnt 'sport = :5432 or sport = :27017 or sport = :27018')
if [[ -n $puertos ]]; then
    printf '%s\n' "$puertos" >&2
    exit 1
fi

servicios=$(sudo -n systemctl list-unit-files --no-legend --no-pager |
    awk '$1 ~ /^(mongo|postgresql).*\.service$/ { print $1 }')
if [[ -n $servicios ]]; then
    printf '%s\n' "$servicios" >&2
    exit 1
fi

printf 'Sin procesos, paquetes, servicios ni puertos de ensayo de MongoDB o PostgreSQL.\n'
