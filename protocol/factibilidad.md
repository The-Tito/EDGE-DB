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
