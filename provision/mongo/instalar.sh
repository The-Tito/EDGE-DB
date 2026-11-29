#!/usr/bin/env bash
# Uso en la Pi: bash instalar.sh DIRECTORIO_CON_ARTEFACTOS
set -euo pipefail

[[ $# == 1 && $(dpkg --print-architecture) == arm64 && $EUID != 0 ]]
herramientas=$(cd -- "$(dirname -- "$0")" && pwd -P)
artefactos=$(realpath -e -- "$1")
bash "$herramientas/verificar_limpieza.sh" >&2
(cd "$artefactos" && sha256sum -c "$herramientas/artefactos.sha256") >&2

montaje=$(mktemp -d /var/tmp/edge-mongo-37.XXXXXXXX)
trap 'rm -rf -- "$montaje"' EXIT

tar -xzf "$artefactos/mongodb.ce.pi4.r7.0.40.tar.gz" -C "$montaje" -- mongod mongo
dpkg-deb -x "$artefactos/libssl1.1_1.1.1w-0+deb11u8_arm64.deb" "$montaje/deb"
mkdir "$montaje/openssl11" "$montaje/db"
for biblioteca in libssl.so.1.1 libcrypto.so.1.1; do
    install -m 644 "$montaje/deb/usr/lib/aarch64-linux-gnu/$biblioteca" "$montaje/openssl11/"
done
rm -rf -- "$montaje/deb"
install -m 644 "$herramientas/factibilidad.yaml" "$montaje/"
LD_LIBRARY_PATH="$montaje/openssl11" "$montaje/mongod" --version >&2
touch "$montaje/.edge-mongo-37"
trap - EXIT
printf '%s\n' "$montaje"
