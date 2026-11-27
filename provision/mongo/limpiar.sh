#!/usr/bin/env bash
# Uso en la Pi, tras apagar el motor y exportar la evidencia: bash limpiar.sh MONTAJE
set -euo pipefail

[[ $# == 1 && $EUID != 0 && -d $1 && ! -L $1 ]]
montaje=$(realpath -e -- "$1")
[[ $montaje =~ ^/var/tmp/edge-mongo-37\.[[:alnum:]]{8}$ ]]
[[ -O $montaje && -f $montaje/.edge-mongo-37 ]]
herramientas=$(cd -- "$(dirname -- "$0")" && pwd -P)
bash "$herramientas/verificar_limpieza.sh"
rm -rf -- "$montaje"
test ! -e "$montaje"
printf 'Montaje temporal retirado.\n'
