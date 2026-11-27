# Factibilidad de PostgreSQL en Raspberry A

El paso 3.6 usa Debian Trixie ARM64 y el servidor y cliente `17.12-0+deb13u1`.
El destino es `edge-a-usb`. El ensayo presupone que no hay otro motor
instalado o activo y que no existe un clúster previo. Registrar el inventario
de paquetes con `dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n'`.

Con acceso a Internet en la Pi se pueden instalar el servidor y el cliente
versionados con APT y `--no-install-recommends`. Si la Pi carece de salida,
`apt-get --print-uris` proporciona el lote y `apt-cache show` sus SHA-256.
El ensayo usa esta segunda vía. Descargar en la Mac, transferir por USB y
verificar los 25 archivos en la Pi antes de instalarlos con `dpkg -i ./*.deb`.
Conservar el inventario inicial como `paquetes-antes.txt` y los paquetes bajo
`debs/` en el directorio temporal `/var/tmp/edge-postgres-36`.

Copiar ahí los scripts, la configuración y `telemetry/muestreador.sh`.
Ejecutar `sudo -n bash probar.sh` desde ese directorio. El script usa el clúster
`17/main` creado por Debian, lo restringe al socket Unix, carga los seis casos
y valida ambas consultas antes y después de reiniciar. Cada medición de
consulta usa una sesión de psql en la Pi con 72 repeticiones y pausas de 250 ms.
El muestreador escribe a 1 Hz en tmpfs. El RSS total por proceso incluye
páginas compartidas en más de un proceso. Las lecturas puntuales de PSS
reparten las páginas compartidas entre los procesos que las usan.

Exportar el log del servidor y el directorio del ensayo, excluyendo `debs/`.
Ejecutar `sudo -n bash limpiar.sh` para retirar el clúster creado y verificar
que solo se purga el lote del ensayo. Exportar el registro de limpieza antes
de retirar el directorio temporal.
