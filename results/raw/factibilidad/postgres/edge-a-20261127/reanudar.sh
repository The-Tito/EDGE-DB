#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
cd debs
sha256sum --status -c sha256-debian.txt
pendientes=()
for archivo in ./*.deb; do
    paquete=$(dpkg-deb -f "$archivo" Package)
    estado=$(dpkg-query -W -f='${db:Status-Status}' "$paquete" 2>/dev/null || :)
    case "$estado" in
        installed|unpacked) ;;
        *) pendientes+=("$archivo") ;;
    esac
done
if ((${#pendientes[@]})); then
    dpkg --unpack "${pendientes[@]}"
fi
dpkg --configure --pending
dpkg --audit
pg_lsclusters
