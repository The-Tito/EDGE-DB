# ADR-006 · MongoDB comunitario para el piloto en Raspberry A

Aceptado por el alumno el 2026-11-27. D-44 cierra A-06 en el paso 3.3 de T-14.

## Decisión

Usar en el piloto MongoDB Community 7.0.40 de `themattman`, compilación
`d18b92bf3d150c32f129aba9317efb627d3f5ab1`. El archivo
`mongodb.ce.pi4.r7.0.40.tar.gz` queda fijado por SHA-256
`ebbf873eeee24f2fedf7f418e08d0acd7fd68016ba46a0c6fda18b93fb44e7fa`.
Para reproducir el arranque, usar las bibliotecas del paquete Debian ARM64
`libssl1.1_1.1.1w-0+deb11u8_arm64.deb` mediante `LD_LIBRARY_PATH` limitado al proceso.
[Procedencia y huellas](../mongodb-opciones.md#preparación-del-ensayo--2026-11-27)

## Evidencia y alternativas

- La compilación comunitaria arrancó en DietPi 10.9.3, insertó y consultó un documento
  sintético y lo recuperó tras reiniciar `mongod`. Su RSS mediano en reposo fue de
  145,25 MiB. La configuración del ensayo usó WiredTiger con un máximo de caché de 0.25 GB.
  [Registro de factibilidad](../factibilidad.md)
- MongoDB 9.0.8 oficial para Ubuntu ARM64 resolvió sus dependencias y terminó por SIGILL
  al consultar la versión. El proveedor requiere ARMv8.2-A para el binario y la Pi tiene
  un Cortex-A53 ARMv8.0. [Salida del ensayo](../../results/raw/analisis/mongodb/edge-a-20261127/oficial-9.0.8.txt) · [Requisito del fabricante](https://www.mongodb.com/docs/manual/administration/production-notes/#arm64)
- MongoDB 4.4.18 oficial requiere la misma ABI de OpenSSL 1.1 y su rama terminó soporte.
  Un build propio requeriría fijar el entorno de compilación y evaluar la corrección de WiredTiger
  en ARM sin LSE. [Análisis de opciones](../mongodb-opciones.md#validación-de-la-selección--2026-11-27)

## Consecuencias

En la etapa 4 se comprobará la equivalencia de Q1 y Q2. En el piloto se medirán recursos
bajo carga, fallos y estabilidad con la concurrencia prevista. A-07 se reconsiderará si
la evidencia posterior justifica una extensión documental. [Riesgo de WiredTiger sin LSE](https://jira.mongodb.org/browse/WT-9256)
