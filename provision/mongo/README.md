# MongoDB comunitario en Raspberry A

T-04 usa MongoDB 7.0.40 de `themattman` y OpenSSL 1.1 de Debian ARM64 según
[ADR-006](../../protocol/decisiones/ADR-006-mongodb.md). Descarga los dos archivos
en la Mac con los nombres de [artefactos.sha256](artefactos.sha256) y comprueba
sus hashes con `shasum -a 256 -c`. Las fuentes son la
[publicación comunitaria](https://github.com/themattman/mongodb-raspberrypi-binaries/releases/tag/r7.0.40-rpi-unofficial)
y el [archivo histórico de Debian](https://snapshot.debian.org/file/211e9b6e8030213a097192a1d3b83b99c71ceba3).

Transfiere los artefactos, los archivos de este directorio y
[sondas.js](../../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/sondas.js)
a un directorio temporal en `edge-a-usb`. Desde ese directorio en la Pi,
ejecuta como el usuario de SSH con acceso administrativo para consultar systemd:

```sh
montaje=$(bash instalar.sh .)
bash probar.sh "$montaje" sondas.js
```

La instalación comprueba la ausencia de ambos motores, coteja los hashes de
nuevo y extrae el servidor, el cliente y las dos bibliotecas al directorio
temporal que devuelve. `probar.sh` usa la configuración versionada, limita
`LD_LIBRARY_PATH` al ensayo e inicia el servidor en `127.0.0.1:27018`. Carga
las seis visitas, reinicia y valida su persistencia y las 72 repeticiones de
cada consulta. El log del servidor queda en `$montaje/mongod.log`.

Exporta las salidas y el log a la Mac. Después retira el montaje y ejecuta
la comprobación de limpieza desde la Pi:

```sh
bash limpiar.sh "$montaje"
bash verificar_limpieza.sh
```

El script de limpieza comprueba la ruta y el marcador del montaje antes de
retirarlo. El directorio de transferencia se retira aparte. Las capturas de
memoria en reposo, Q1 y Q2 se conservan en los ensayos originales de
[Factibilidad](../../protocol/factibilidad.md).
