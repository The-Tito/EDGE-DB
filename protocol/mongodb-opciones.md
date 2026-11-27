# MongoDB en Raspberry Pi Zero 2 W · Paso 3.1

Revisión documental del 2026-11-27 para T-14, S1 y A-06. La recomendación para 3.2 queda
sujeta a la auditoría del alumno. La decisión de versión se toma en 3.3 con evidencia de Raspberry A.

## Qué condiciona la factibilidad

- **CPU.** La Zero 2 W tiene Cortex-A53 y 512 MB de RAM. El sistema de A declara `aarch64` y
  el Cortex-A53 implementa ARMv8-A de base. MongoDB exige ARMv8.2-A o posterior para sus binarios
  ARM64 desde 5.0 y aplicó el mismo mínimo a los binarios de 4.4 desde 4.4.19 y de 4.2 desde 4.2.24.
  [Inventario de A](../hardware/edge-a.json) · [Raspberry Pi](https://www.raspberrypi.com/documentation/computers/zero.html) · [Arm](https://documentation-service.arm.com/static/6040c321ee937942ba301626) · [MongoDB, requisito ARM64](https://www.mongodb.com/docs/manual/administration/production-notes/#arm64) · [SERVER-71772](https://jira.mongodb.org/browse/SERVER-71772)
- **WiredTiger.** El equipo del motor documentó que algunas operaciones atómicas en ARM sin LSE no
  dan la barrera de memoria que supone su código concurrente. Compilar para la ISA de la Pi y conseguir
  que arranque son comprobaciones distintas de verificar persistencia y corrección bajo concurrencia.
  [WT-9256](https://jira.mongodb.org/browse/WT-9256) · [SERVER-71772](https://jira.mongodb.org/browse/SERVER-71772)
- **Sistema.** La captura de DietPi 10.9.3 registra Debian 13 arm64, glibc 2.41 y OpenSSL 3.5.9.
  El paquete OpenSSL de Trixie ofrece `libssl.so.3` y `libcrypto.so.3`. La matriz de MongoDB
  Community lista Debian 13 para `x86_64` y ofrece `arm64` en otras plataformas, entre ellas Ubuntu.
  [Captura del SO](../results/raw/analisis/so/dietpi/dietpi-arranque1/estatico.txt) · [Debian, archivos de libssl3t64](https://packages.debian.org/trixie/arm64/libssl3t64/filelist) · [Matriz de MongoDB Community](https://www.mongodb.com/docs/community-platform-support/)
- **Memoria.** El arranque del binario, la operación con WiredTiger y el consumo total de memoria
  se verifican por separado. En 3.2 se recoge evidencia de arranque en el montaje de Fase 0. La
  configuración explícita de caché y la medición bajo consulta corresponden al ciclo de factibilidad
  y al piloto. El código upstream de 7.0.40 impone `cacheSizeGB >= 0.25` y el manual distingue ese
  máximo de caché interna del consumo total de memoria del proceso. Se verificará el valor admitido
  por el binario elegido. [Fase 0](../telemetry/fase0.md) · [Plan de etapa 3](../context/etapas/etapa-3.md) · [Configuración en el código 7.0.40](https://github.com/mongodb/mongo/blob/r7.0.40/src/mongo/db/storage/wiredtiger/wiredtiger_global_options.idl#L38-L48) · [Configuración de WiredTiger](https://www.mongodb.com/docs/v7.0/reference/configuration-options/#mongodb-setting-storage.wiredTiger.engineConfig.cacheSizeGB)

## Opciones

| Opción | Procedencia y soporte | Encaje en A |
|---|---|---|
| **9.0.8 oficial, Ubuntu 22.04 ARM64** | MongoDB Community, versión estable publicada en noviembre de 2026. El catálogo incluye un archivo que permite revisar el ejecutable por separado. [Notas de versión](https://www.mongodb.com/docs/manual/release-notes/9.0/#patch-releases) · [Catálogo oficial](https://www.mongodb.com/try/download/community-edition/releases) | Control de incompatibilidad de CPU. El enlace dinámico debe resolverse antes de poder atribuir un fallo a la ISA. `SIGILL` es el resultado esperado si el proceso llega a una instrucción incompatible. |
| **4.4.18 oficial, Ubuntu 20.04 ARM64** | Disponible en el índice focal del fabricante. 4.4 terminó su soporte en febrero de 2024. El catálogo conserva parches posteriores, incluido 4.4.32, a los que ya se aplica el mínimo de ARMv8.2-A. [Índice APT arm64](https://repo.mongodb.org/apt/ubuntu/dists/focal/mongodb-org/4.4/multiverse/binary-arm64/Packages.gz) · [Anuncio 4.4.18](https://www.mongodb.com/community/forums/t/mongodb-4-4-18-is-released/200744) · [Fin de soporte](https://www.mongodb.com/legal/support-policy/legacy) | 4.4.18 queda antes del cambio de ISA. Su paquete declara `libssl1.1 (>= 1.1.0)` y `libcurl4`, entre otras dependencias. El OpenSSL 3 de Trixie no satisface la ABI 1.1. Conserva además el riesgo de corrección en ARM sin LSE. |
| **7.0.40 comunitario, `themattman`** | Archivo para Cortex-A72 publicado el 14 de agosto de 2026, con SHA-256 y prueba de humo reportada en Pi 4. Un participante reportó ese mismo archivo en Pi 3B+ con Cortex-A53, 1 GB y Arch Linux arm64. El binario de terceros carece de soporte del fabricante y upstream ya publicó 7.0.48 con correcciones adicionales. [Publicación](https://github.com/themattman/mongodb-raspberrypi-binaries/releases/tag/r7.0.40-rpi-unofficial) · [Informe Pi 3B+](https://github.com/themattman/mongodb-raspberrypi-binaries/issues/23#issuecomment-5324887518) · [Notas de 7.0](https://www.mongodb.com/docs/v7.0/release-notes/7.0/) | Candidato experimental con el antecedente más cercano de CPU. El ELF exige OpenSSL 1.1, por lo que haría falta aportar esa ABI al proceso. Quedan por verificar arranque, persistencia y memoria en la Zero 2 W. |
| **Compilación propia para ARMv8.0** | Permite fijar etiqueta y commit upstream, toolchain, sysroot Trixie, opciones y parches. La receta de terceros describe un ejemplo de otra versión. El código de build de 7.0.40 elige ARMv8.2-A por defecto y su documentación pide unos 13 GB libres para los binarios principales. [Receta comunitaria](https://github.com/themattman/mongodb-raspberrypi-binaries/blob/main/docs/compile.md) · [Build de MongoDB 7.0.40](https://github.com/mongodb/mongo/blob/r7.0.40/docs/building.md) · [Opciones ARM de SCons](https://github.com/mongodb/mongo/blob/r7.0.40/SConstruct#L3242-L3280) | Reserva si se justifica resolver la ABI con un build controlado. Habría que compilar fuera de la Pi y revisar la corrección de WiredTiger sin LSE antes de interpretar una prueba de estabilidad. |

También se revisaron `123swk123` y `zcube`. El primero publica un alfa con una prueba reportada en
LonganPi 3H. El segundo guarda binarios de 2022 de las ramas 5.0 y 6.0, ambas fuera de soporte.
La evidencia disponible favorece el 7.0.40 comunitario como primer candidato experimental.
[Publicación alfa](https://github.com/123swk123/mongodb-armv8-a/releases/tag/v7.3.4-alpha) · [Binarios de zcube](https://github.com/zcube/mongodb-for-armv8.0-a/tree/main/binary) · [Fin de soporte por rama](https://www.mongodb.com/legal/support-policy/legacy)

## Huellas y bibliotecas de los artefactos

| Archivo fijado | SHA-256 publicado | Evidencia de dependencias |
|---|---|---|
| `mongodb-linux-aarch64-ubuntu2204-9.0.8.tgz` | `345a1ee1312828d6f2c9af6138c608eade9d32e1443092d16dad31c428840cf5` | El índice oficial del paquete Jammy correspondiente declara `libc6 >= 2.35`, `libcurl4` y `libssl3`. Comprobar las bibliotecas del tarball concreto antes de ejecutarlo. [SHA-256 oficial](https://fastdl.mongodb.org/linux/mongodb-linux-aarch64-ubuntu2204-9.0.8.tgz.sha256) · [Índice Jammy arm64](https://repo.mongodb.org/apt/ubuntu/dists/jammy/mongodb-org/9.0/multiverse/binary-arm64/Packages.gz) |
| `mongodb.ce.pi4.r7.0.40.tar.gz` | `ebbf873eeee24f2fedf7f418e08d0acd7fd68016ba46a0c6fda18b93fb44e7fa` | El SHA-256 de la descarga coincide con el publicado. El ELF AArch64 declara `libssl.so.1.1`, `libcrypto.so.1.1`, `libcurl.so.4` con `CURL_OPENSSL_4` y `libstdc++.so.6` con `GLIBCXX_3.4.29`. Trixie ofrece `libstdc++6` de GCC 14.2. [Publicación](https://github.com/themattman/mongodb-raspberrypi-binaries/releases/tag/r7.0.40-rpi-unofficial) · [libstdc++6 de Trixie](https://packages.debian.org/trixie/arm64/libstdc%2B%2B6) |
| `mongodb-org-server_4.4.18_arm64.deb` | `c4ab4e73575821725128144ee7b9cf5df90d7a41ef7cd1e2a3cbe7d5977e6c77` | El SHA-256 de la descarga coincide con el índice Focal. El ELF AArch64 declara `libssl.so.1.1`, `libcrypto.so.1.1` y `libcurl.so.4`. [Índice Focal arm64](https://repo.mongodb.org/apt/ubuntu/dists/focal/mongodb-org/4.4/multiverse/binary-arm64/Packages.gz) |

Para reproducir la revisión estática en la Mac, extraer `mongod` del archivo, cotejar el hash de la
descarga con el publicado y ejecutar `xcrun llvm-objdump -f -p /ruta/al/mongod`. La sección dinámica
muestra las entradas `NEEDED` y `Version References`. En Linux se puede consultar la misma información
con `readelf -h -d -V /ruta/al/mongod`. La inspección del ELF describe dependencias y arquitectura.
La descarga del archivo 9.0.8 excedió el tiempo de espera. Para ese candidato se conserva el hash
publicado y el índice del paquete Jammy como referencia. Queda pendiente cotejar el archivo completo
y confirmar las dependencias de su `mongod` antes de ejecutarlo.

## Q1, Q2 y diferencias con el antecedente

El antecedente fijó MongoDB `8.0.32` en su `docker-compose.yml`. ADR-001 requiere operaciones que se
pueden expresar con operadores disponibles en 4.4, 7.0 y 8.0. Es una comprobación de sintaxis y diseño. Los resultados,
planes y tiempos se verificarán en el motor y dataset de este experimento. [ADR-001](decisiones/ADR-001-dataset-visitas.md) · [Código de agregación de 4.4.18](https://github.com/mongodb/mongo/tree/r4.4.18/src/mongo/db/pipeline)

| Consulta | Operaciones previstas | Qué comprobar en etapa 4 |
|---|---|---|
| Q1 | `$unwind` para `medicamentos[]`, `$match` por duración, `$multiply` para dosis diaria, `$year` y `$group` por año y medicamento. | Resultados equivalentes y misma interpretación de fechas y valores numéricos. |
| Q2 | `$match` por estado y fecha, `$sort` por IMC sin índice en el campo de ordenamiento y `$limit` para Top-K. | Conteo de candidatos, desempate acordado y `explain` para comprobar si el ordenamiento conserva solo los K mejores y si escribe temporales. |

En 4.4, `aggregate` requiere `allowDiskUse: true` explícito para habilitar el uso de disco por las
etapas que lo admiten cuando alcanzan su límite. El límite predeterminado del ordenamiento bloqueante
es 100 MiB. Desde 6.0, `allowDiskUseByDefault` gobierna el comportamiento predeterminado y la opción
por consulta puede fijarse explícitamente. Un `$sort` seguido de `$limit` puede mantener solo K
documentos y cambiar la presión de memoria de Q2. Se documentará la opción efectiva y el plan de
ejecución con la versión seleccionada. [Valor predeterminado en 4.4.18](https://github.com/mongodb/mongo/blob/r4.4.18/src/mongo/db/pipeline/aggregation_request.h#L347-L353) · [Límite en 4.4.18](https://github.com/mongodb/mongo/blob/r4.4.18/src/mongo/db/query/query_knobs.idl#L236-L245) · [Uso de disco en agregación](https://www.mongodb.com/docs/manual/reference/limits/#aggregation-pipeline-memory) · [Optimización de `$sort` y `$limit`](https://www.mongodb.com/docs/manual/core/aggregation-pipeline-optimization/#sort-limit-coalescence)

## Recomendación para 3.2

1. **Usar 9.0.8 oficial como control.** Confirmar el SHA-256, las bibliotecas requeridas y la
   versión de cada una en A. Si el cargador resuelve las dependencias, ejecutar `mongod --version`
   y conservar el código de salida y el error literal. Si falla el cargador, registrar esa causa
   antes de atribuir el resultado a la CPU.
2. **Probar 7.0.40 comunitario como primer candidato** si el alumno aprueba aportar OpenSSL 1.1 al
   proceso de prueba. Debian publica el paquete `libssl1.1` de Bullseye para ARM64. Para conservar
   la base de DietPi, extraer solo esas bibliotecas a un directorio del ensayo, registrar versión
   y SHA-256 y resolverlas solo para ese proceso. Verificar arranque, escritura, lectura, persistencia
   tras reinicio y memoria en reposo con datos sintéticos. Registrar el resultado y la limpieza.
   [Paquete Debian para ARM64](https://packages.debian.org/bullseye/arm64/libssl1.1)
3. **Reservar 4.4.18 y compilación propia** para el caso en que el primer candidato quede descartado
   y el alumno decida que el ensayo adicional aporta evidencia. Mantener DietPi como base de la
   comparación. Si ningún candidato cumple, llevar la evidencia y su alcance a A-06 en el paso 3.3.

En A se probará un solo candidato a la vez. En `results/raw/analisis/mongodb/` se registrarán el
archivo y su hash, la salida de diagnóstico, la etapa del fallo y los logs de arranque, consulta,
memoria o limpieza que correspondan. Los archivos binarios examinados en la Mac son insumos del
ensayo. La viabilidad y las cifras experimentales se determinan en la Raspberry real (ADR-003).

## Validación de la selección · 2026-11-27

La auditoría reprodujo las huellas de 7.0.40 y 4.4.18 y confirmó en ambos ELF las entradas
`NEEDED` para `libssl.so.1.1` y `libcrypto.so.1.1`. Conservamos 7.0.40 como primer candidato
experimental por el reporte de esa misma compilación en Cortex-A53. El archivo 4.4.18 tiene
procedencia oficial, pero comparte la dependencia que falta en Trixie y su rama terminó soporte.
Por ello, si el único fallo de 7.0.40 es la ausencia de OpenSSL 1.1, pasar directamente a 4.4.18
repetiría ese obstáculo. El alcance de ese resultado sería «dependencia ausente en el montaje».
El alfa 7.3.4 tiene evidencia en otra placa y menor respaldo para A. Una compilación propia tendría
sentido si se prioriza enlazar con las bibliotecas nativas de Trixie y se puede documentar la
corrección de WiredTiger sin LSE. [Publicación de 7.0.40](https://github.com/themattman/mongodb-raspberrypi-binaries/releases/tag/r7.0.40-rpi-unofficial) · [Cambio de requisito en 4.4](https://jira.mongodb.org/browse/SERVER-71772) · [WT-9256](https://jira.mongodb.org/browse/WT-9256)

9.0.8 conserva su papel de control. Si llega a imprimir la versión, el arranque de `mongod` con
un directorio de prueba aporta la siguiente observación. La atribución a la CPU requiere registrar
la señal o el error efectivo y descartar primero un fallo del cargador. Solo la Raspberry A puede
aportar evidencia de persistencia, ejecución de consultas y memoria para A-06.

## Preparación del ensayo · 2026-11-27

Se preparó el mismo MongoDB Community 9.0.8 para Ubuntu 22.04 ARM64 desde el paquete
oficial `mongodb-org-server_9.0.8_arm64.deb`. El SHA-256 calculado coincide con el índice
APT: `dd41285c932baa2da4066ad92a417a071b6c6220d2846c0cb9b9745239a5aff9`. Se extrajo
`mongod` en la Mac. El ELF es AArch64 y declara `libssl.so.3`, `libcrypto.so.3` y
`libcurl.so.4` entre sus dependencias. [Índice oficial de MongoDB](https://repo.mongodb.org/apt/ubuntu/dists/jammy/mongodb-org/9.0/multiverse/binary-arm64/Packages.gz)

Para el comunitario se extrajeron `libssl.so.1.1` y `libcrypto.so.1.1` del paquete
Debian ARM64 `libssl1.1_1.1.1w-0+deb11u8_arm64.deb`. Se obtuvo del archivo histórico
de Debian y su SHA-256 coincide con el de la ficha oficial:
`0fba4e602e499c97c4b623bd56295115667c312ff583221a71b476dd6983a5e0`.
[Archivo de Debian](https://snapshot.debian.org/file/211e9b6e8030213a097192a1d3b83b99c71ceba3) · [Ficha del paquete](https://packages.debian.org/bullseye/arm64/libssl1.1)
