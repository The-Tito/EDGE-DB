#!/usr/bin/env bash
set -euo pipefail
cd "$1"
ulimit -c 0
export LD_LIBRARY_PATH="$PWD/openssl11"
pid=
trap 'if [[ -n "$pid" ]]; then kill -TERM "$pid" 2>/dev/null || true; wait "$pid" || true; fi' EXIT
client() {
    ./mongo --norc --quiet --host 127.0.0.1 --port 27018 edge_test "$@"
}
hostname
sha256sum mongodb.ce.pi4.r7.0.40.tar.gz openssl11/*.so.1.1
vcgencmd_bin=$(command -v vcgencmd)
sudo -n "$vcgencmd_bin" get_throttled
mkdir db
./mongod --dbpath "$PWD/db" --bind_ip 127.0.0.1 --port 27018 \
    --logpath "$PWD/mongod.log" --wiredTigerCacheSizeGB 0.25 &
pid=$!
for ((attempt=0; attempt<20; attempt++)); do
    kill -0 "$pid"
    if timeout 5 bash -c '"$@"' _ ./mongo --norc --quiet --port 27018 --eval 'assert.commandWorked(db.adminCommand({ping:1}))' >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
client --eval 'var fase="datos"' sondas.js
for fase in q1 q2; do
    archivo="/dev/shm/$(basename "$PWD").$fase.csv"
    sudo -n bash ./muestreador.sh 15 "$archivo" mongod &
    sampler=$!
    cat /proc/uptime
    timeout 45 ./mongo --norc --quiet --host 127.0.0.1 --port 27018 edge_test --eval "var fase='$fase'" sondas.js
    cat /proc/uptime
    wait "$sampler"
done
kill -TERM "$pid"
wait "$pid"
pid=
sudo -n "$vcgencmd_bin" get_throttled
