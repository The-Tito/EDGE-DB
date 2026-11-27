#!/usr/bin/env bash
# Retira el clúster y los paquetes introducidos por este ensayo.
set -euo pipefail

[[ $(hostname) == edge-a && $EUID == 0 ]]
[[ $(pwd -P) == /var/tmp/edge-postgres-36 ]]
[[ "$(pg_lsclusters -h | awk '{print $1, $2, $3}')" == '17 main 5432' ]]
mapfile -t paquetes < <(for archivo in debs/*.deb; do dpkg-deb -f "$archivo" Package; done)
[[ ${#paquetes[@]} == 25 ]]
for paquete in "${paquetes[@]}"; do
    if awk -v paquete="$paquete" '$1 == "ii" && $2 == paquete { encontrado=1 } END { exit !encontrado }' paquetes-antes.txt; then
        printf 'Paquete preexistente: %s\n' "$paquete" >&2
        exit 1
    fi
done

apt-get -s purge "${paquetes[@]}" > purga-simulada.txt
while read -r operacion paquete _; do
    case $operacion in Remv|Purg) ;; *) continue ;; esac
    printf '%s\n' "${paquetes[@]}" | grep -Fx -- "${paquete%%:*}" > /dev/null
done < purga-simulada.txt

pg_dropcluster --stop 17 main
DEBIAN_FRONTEND=noninteractive apt-get -y purge "${paquetes[@]}"
dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' > paquetes-despues.txt
diff -u <(sort paquetes-antes.txt) <(sort paquetes-despues.txt)
if pgrep -ax postgres || ss -H -lnt 'sport = :5432' | grep .; then
    exit 1
fi
printf '%s\n' 'Sin proceso postgres ni puerto 5432. El inventario de paquetes coincide.'
systemctl list-units --all 'postgresql*' --no-legend
