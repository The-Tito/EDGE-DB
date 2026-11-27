# Registro de factibilidad de motores

## Ensayo preliminar en Raspberry A · 2026-11-27

| Motor | Artefacto y método | Arranque y operación | Memoria basal | Memoria bajo Q1/Q2 | Evidencia |
|---|---|---|---|---|---|
| MongoDB 9.0.8 oficial | Paquete Ubuntu Jammy ARM64 verificado por SHA-256 y extraído en un directorio temporal | El cargador resolvió las bibliotecas. `mongod --version` terminó con `Illegal instruction` y código 132 (SIGILL). | Sin medición | Sin medición | [Salida del binario oficial](../results/raw/analisis/mongodb/edge-a-20261127/oficial-9.0.8.txt) |
| MongoDB 7.0.40 comunitario | Archivo de `themattman`, commit `d18b92bf3d150c32f129aba9317efb627d3f5ab1`. OpenSSL 1.1 de Debian limitado mediante `LD_LIBRARY_PATH` a los procesos del ensayo. | Inició con WiredTiger, insertó y leyó un documento sintético. Una nueva instancia recuperó el documento después del cierre de la primera. Ambos cierres terminaron con código 0. | RSS mediano de 145,25 MiB. Memoria disponible mediana de 331,18 MiB. 121 muestras durante 119,99 s. | Pendiente del dataset y de las consultas de etapa 4 | [Resultado del ensayo](../results/raw/analisis/mongodb/edge-a-20261127/comunitario-7.0.40.txt) · [Log del motor](../results/raw/analisis/mongodb/edge-a-20261127/mongod.log) · [Resumen](../results/raw/analisis/mongodb/edge-a-20261127/resumen.json) |

El ensayo se ejecutó en DietPi 10.9.3 sobre Debian 13 ARM64 con el intercambio desactivado.
El comunitario escuchó en `127.0.0.1:27018` con el máximo de caché de WiredTiger fijado por
`--wiredTigerCacheSizeGB 0.25`. Tras verificar persistencia se dejó en reposo y se capturó RSS,
memoria disponible, temperatura y contadores de la Pi con el muestreador a 1 Hz en tmpfs.
El contador OOM se mantuvo en cero y el firmware devolvió `0x0` en todas las muestras.

La sesión por USB terminó con código 255 por pérdida del enlace. Se recuperaron por el hotspot
las 121 muestras y los dos cierres del motor con código 0. Los SHA-256 de los archivos recuperados
coincidieron. El reloj de la Pi estaba atrasado unos 15 393 s respecto a la Mac. La duración de la
serie se calculó con `/proc/uptime`. Se verificó la limpieza después de exportar la evidencia.
[Desfase registrado](../results/raw/analisis/mongodb/edge-a-20261127/reloj-usb.csv) · [Hashes en la Pi](../results/raw/analisis/mongodb/edge-a-20261127/sha256-pi.txt) · [Limpieza](../results/raw/analisis/mongodb/edge-a-20261127/limpieza.txt)

D-44 cierra A-06 y elige el comunitario para el piloto. [ADR-006](decisiones/ADR-006-mongodb.md) El ensayo comprueba el recorrido de humo y el
reposo del comunitario. La estabilidad bajo concurrencia y el consumo de las consultas permanecen
pendientes. [Análisis de candidatos](mongodb-opciones.md) · [Riesgo documentado de WiredTiger sin LSE](https://jira.mongodb.org/browse/WT-9256)

## Q1 y Q2 preliminares en MongoDB · 2026-11-27

En Raspberry A se ejecutó MongoDB 7.0.40 con la configuración de ADR-006 y acceso
por Ethernet USB. Se prepararon seis documentos sintéticos para comprobar el límite de
60 días, la agrupación por año y fármaco, los extremos del periodo de Q2, el filtro por
estado y el desempate por `_id`. La colección solo tenía el índice de `_id`. Las dos
agregaciones fijaron `allowDiskUse: false`.
[Datos, consultas y resultados esperados](../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/sondas.js)

| Consulta | Resultado esperado y observado | Ejecuciones validadas | RSS mediano de mongod | Memoria disponible mediana |
|---|---|---:|---:|---:|
| Q1 | Tres grupos con sumas de dosis diaria de 50, 35 y 50 | 72 | 146,05 MiB | 311,29 MiB |
| Q2 | Visitas 2, 3 y 1 con IMC de 36, 36 y 31 | 72 | 146,64 MiB | 312,78 MiB |

Hubo 15 muestras a 1 Hz por consulta durante ejecuciones repetidas en serie, con una
pausa de 250 ms entre ejecuciones. Los registros muestran `0x0` en todas las muestras
y el contador OOM siguió en cero. La memoria se observó durante la ventana de repetición.
Los picos de cada consulta individual y la comparación con PostgreSQL quedan pendientes.
El reloj de pared de la Pi seguía atrasado y las ventanas se asociaron a las muestras
mediante `/proc/uptime`. Se cotejó el SHA-256 de ambos CSV y del log, se comprobó el
cierre del servidor y se retiraron los archivos temporales.
[Salida](../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/ensayo.txt) · [Resumen](../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/resumen.json) · [Limpieza](../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/limpieza.txt)

## PostgreSQL en Raspberry A · intento interrumpido del 2026-11-27

| Motor | Artefacto y método | Instalación | Arranque, Q1, Q2 y memoria | Evidencia |
|---|---|---|---|---|
| PostgreSQL 17.12 | Servidor y cliente Debian ARM64 `17.12-0+deb13u1` y dependencias del índice de APT. Los 25 paquetes se transfirieron por USB y pasaron SHA-256 en la Pi. | Interrumpida. La última salida de `dpkg` corresponde al desempaquetado de `libllvm19`. La Pi dejó de responder y el estado final de los paquetes quedó pendiente de inspección. | Pendientes | [Salida de dpkg](../results/raw/factibilidad/postgres/edge-a-20261127/dpkg-usb.txt) · [Hashes](../results/raw/factibilidad/postgres/edge-a-20261127/sha256-debian.txt) · [Sondas](../provision/postgres/README.md) |

### Recuperación y ensayo completado por USB

La Pi volvió a responder con un tiempo de actividad de unos 21 s. El arranque
anterior no quedó disponible en el journal. `dpkg --audit` encontró dependencias
desempaquetadas y pendientes de configurar. Se comprobó el lote y se reanudó en una
unidad transitoria de systemd. `dpkg --audit` quedó limpio y arrancó PostgreSQL
17.12 de Debian sobre AArch64. Para el ensayo se aplicó la configuración versionada
y se usó un socket Unix. Las seis visitas persistieron tras reiniciar PostgreSQL.
Q1 y Q2 devolvieron las mismas salidas que las sondas de MongoDB en 72 repeticiones
por consulta. [Recuperación](../results/raw/factibilidad/postgres/edge-a-20261127/dpkg-final.txt) · [Salida del ensayo](../results/raw/factibilidad/postgres/edge-a-20261127/ensayo.txt)

| Ventana | Muestras a 1 Hz | Memoria disponible mediana | RSS sumado mediano | PSS puntual |
|---|---:|---:|---:|---:|
| Reposo | 121 | 384,04 MiB | 61,02 MiB | 22,24 MiB |
| Q1 | 15 | 382,07 MiB | 76,96 MiB | 27,44 MiB |
| Q2 | 15 | 378,80 MiB | 76,87 MiB | 27,36 MiB |

El RSS sumado cuenta páginas compartidas en más de un proceso. El PSS las reparte
entre los procesos que las usan y se tomó una vez por ventana. La captura de Q1 y Q2
se hizo con una sola sesión psql en la Pi, intercalando las consultas con pausas de
250 ms. Cada plan usó quicksort en memoria y no mostró bloques temporales con estos
datos. En las tres ventanas el contador OOM no aumentó y el firmware devolvió
`0x0`. El ensayo verifica factibilidad y persistencia con datos sintéticos.
El piloto medirá rendimiento y estabilidad con el volumen y la concurrencia del
experimento. [Resumen verificable](../results/raw/factibilidad/postgres/edge-a-20261127/resumen.json) · [Plan Q1](../results/raw/factibilidad/postgres/edge-a-20261127/q1-plan.txt) · [Plan Q2](../results/raw/factibilidad/postgres/edge-a-20261127/q2-plan.txt)

El clúster se detuvo y se retiraron los 25 paquetes del ensayo. El inventario de
paquetes volvió a coincidir con el inicial y se verificó la ausencia de procesos
y del puerto 5432. Se retiraron los directorios temporales y quedó la cuenta de
sistema `postgres` que creó Debian. [Comprobación de limpieza](../results/raw/factibilidad/postgres/edge-a-20261127/limpieza.txt)

## Auditoría de evidencia de MongoDB · paso 3.7

El ensayo comunitario de 3.2 verifica arranque, inserción, consulta, persistencia y
reposo. El ensayo posterior por USB verifica Q1 y Q2 con seis visitas y un cliente.
En ambos se fijó la caché de WiredTiger en 0,25 GB. Coinciden con el manifiesto de
la Pi los SHA-256 del CSV de reposo, los dos CSV de consulta y los dos logs de
`mongod`. La versión aprobada y sus dependencias quedaron fijadas en ADR-006.
[Ensayo de arranque y reposo](../results/raw/analisis/mongodb/edge-a-20261127/) · [Ensayo de consultas](../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/) · [ADR-006](decisiones/ADR-006-mongodb.md)

La comprobación por USB del 2026-11-27 confirmó que no hay procesos ni paquetes
instalados de los dos motores y que los puertos 5432, 27017 y 27018 están libres.
La evidencia de MongoDB se conserva en los directorios de los ensayos originales.
Al inicio de la auditoría faltaba versionar la preparación y limpieza del montaje.
El ejecutor de Q1 y Q2 de ese ensayo parte de un directorio preparado.
[Ejecutor de las sondas](../results/raw/analisis/mongodb/q1-q2-edge-a-20261127/ejecutar.sh)

### Ciclo reproducible de MongoDB por USB

Se verificaron los dos artefactos fijados en ADR-006 en la Mac y en Raspberry A.
El montaje temporal arrancó MongoDB 7.0.40 en `127.0.0.1:27018` con caché de
WiredTiger de 0,25 GB. Se recuperaron seis visitas tras reiniciar y se validaron
72 repeticiones de cada consulta. El log registra dos cierres con código 0.
Se verificaron los SHA-256 de la instalación, la salida del ensayo y el log
exportado. Los scripts retiraron el montaje y comprobaron la ausencia de
procesos, paquetes, servicios y puertos de ambos motores. Las cifras de memoria
corresponden a las capturas originales de reposo, Q1 y Q2.
[Procedimiento](../provision/mongo/README.md) · [Evidencia del ciclo](../results/raw/factibilidad/mongo/edge-a-20261127/)
