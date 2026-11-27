#!/usr/bin/env bash
# Uso: bash probar.sh MONTAJE SONDAS_JS
set -euo pipefail

[[ $# == 2 ]]
sondas=$(realpath -e -- "$2")
cd -- "$1"
[[ -f .edge-mongo-37 ]]
ulimit -c 0
export LD_LIBRARY_PATH="$PWD/openssl11"
pid=

detener() {
    if [[ -n $pid ]]; then
        kill -TERM "$pid"
        wait "$pid"
        pid=
    fi
}
trap detener EXIT

cliente() {
    timeout 60 ./mongo --norc --quiet --host 127.0.0.1 --port 27018 edge_test "$@"
}

iniciar() {
    ./mongod --config "$PWD/factibilidad.yaml" --dbpath "$PWD/db" --logpath "$PWD/mongod.log" --logappend &
    pid=$!
    for ((intento = 0; intento < 20; intento++)); do
        kill -0 "$pid"
        if timeout 3 ./mongo --norc --quiet --port 27018 --eval 'assert.commandWorked(db.adminCommand({ping:1}))' >/dev/null 2>&1; then
            return
        fi
        sleep 1
    done
    printf 'MongoDB no respondió a ping.\n' >&2
    return 1
}

iniciar
cliente --eval 'var fase="datos"' "$sondas"
detener
iniciar
cliente --eval 'assert.eq(6, db.visitas.countDocuments({})); print("Persistencia: seis visitas tras reiniciar")'
for fase in q1 q2; do
    cliente --eval "var fase='$fase'" "$sondas"
done
detener
