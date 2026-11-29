# PostgreSQL en Raspberry A · Paso 3.5

Propuesta del 2026-11-27 para A-08 y T-04. Raspberry A ejecuta DietPi sobre Debian 13
ARM64. La consulta `apt-cache policy postgresql postgresql-17`, hecha por Ethernet USB,
mostró `postgresql-17` sin instalar y candidato `17.12-0+deb13u1` en Trixie ARM64.
En esa comprobación la Pi reportó 462 MiB utilizables, 399 MiB disponibles y 0 MiB de swap.
Estos valores describen una consulta previa a la instalación. La simulación de APT
con `--no-install-recommends` propuso 25 paquetes nuevos, entre ellos servidor,
cliente y `libllvm19`, sin actualizar ni retirar paquetes existentes. [Línea base de Fase 0](../telemetry/fase0.md)

## Elección de versión

| Opción | Ventaja | Costo en este ensayo |
|---|---|---|
| Debian Trixie · `postgresql-17` 17.12 | Ya disponible en los orígenes de DietPi. El catálogo de Debian coincide con el candidato de APT. | La rama 17 difiere de la 18.4 del antecedente. Los planes de ejecución se medirán en la Pi. [Paquete Debian](https://packages.debian.org/trixie/postgresql-17) |
| PGDG para Debian 13 ARM64 | El índice ofrece 17.12, 18.7 y 19.0. La rama 18 facilita contrastar el antecedente si surge una diferencia de versión relevante. | Añade un origen y su llave de firma a la configuración del sistema. Las consultas previstas se pueden formular con PostgreSQL 17. [Instalación para Debian](https://www.postgresql.org/download/linux/debian/) · [Índice ARM64](https://apt.postgresql.org/pub/repos/apt/dists/trixie-pgdg/main/binary-arm64/Packages.gz) |

**Recomiendo PostgreSQL 17.12 de Debian** y registrar la versión completa que entregue APT al
instalar. La rama 17 tiene soporte upstream hasta noviembre de 2029. Q1 requiere desanidar
`medicamentos[]` con `jsonb_array_elements`, filtrar por duración, calcular dosis y agrupar.
Q2 requiere filtrar estado y fechas, convertir IMC a un tipo numérico, ordenar y limitar.
PostgreSQL 17 incluye estas operaciones. [Ciclo de soporte](https://www.postgresql.org/support/versioning/) · [Funciones JSON de PostgreSQL 17](https://www.postgresql.org/docs/17/functions-json.html) · [ADR-001](decisiones/ADR-001-dataset-visitas.md)

## Segunda verificación del 27 de noviembre

Una segunda consulta por USB confirmó la arquitectura arm64 y el candidato
`17.12-0+deb13u1` de Trixie y Trixie Security. APT no mostró candidatos para
18 ni 19 con los orígenes configurados. Antes de instalar el servidor había
405 MiB disponibles de 462 MiB y cero swap. Los 64 MiB propuestos para
`shared_buffers` representan cerca del 14 % de la RAM utilizable. Para equipos
de menos de 1 GiB, la documentación recomienda reservar una proporción menor
que el 25 % habitual en servidores más grandes. El óptimo para A requiere medición.
[Memoria en PostgreSQL 17](https://www.postgresql.org/docs/17/runtime-config-resource.html)

La rama 18 merece una comparación si se busca reproducir la rama del antecedente
o si el piloto revela que las lecturas secuenciales limitan Q1. PostgreSQL 18
introdujo E/S asíncrona para ese tipo de lectura. Para comprobar el beneficio se
necesitan los mismos datos, índices, concurrencia y condiciones de caché en la
misma Pi. Los seis casos verifican los resultados de las consultas. Para comparar
rendimiento se necesita el volumen representativo del piloto. La rama 19 amplía
el soporte hasta 2031. El horizonte del experimento queda cubierto por 17 hasta
2029. Se mantiene 17 como primera candidata para 3.6.
[Novedades de PostgreSQL 18](https://www.postgresql.org/docs/18/release-18.html) · [Soporte de versiones](https://www.postgresql.org/support/versioning/)

## Configuración inicial propuesta

| Parámetro | Valor | Motivo |
|---|---:|---|
| `shared_buffers` | 64 MB | Punto de partida para conservar memoria para procesos, sistema de archivos y consultas. Debe comprobarse con `SHOW` y telemetría real. |
| `work_mem` | 2 MB | Punto de partida por operación de ordenamiento o hash. Q1 puede necesitar varios nodos y Q2 usa un ordenamiento. |
| `hash_mem_multiplier` | 2.0 | Valor predeterminado de 17. Con `work_mem=2MB`, cada operación hash puede usar hasta unos 4 MiB antes de verter a disco según el tipo de nodo. |
| `max_connections` | 8 | Suficiente para verificar con un cliente y para comprobaciones administrativas. Con tres plazas de superusuario y cero reservadas adicionales, quedan cinco plazas ordinarias. |
| `maintenance_work_mem` | 32 MB | Acota el presupuesto por operación de mantenimiento en la prueba, incluida la creación de índices. |
| `autovacuum_work_mem` | 16 MB | Presupuesto por trabajador de autovacuum. Mantener autovacuum habilitado y registrar la actividad que coincida con la captura. |
| `max_parallel_workers_per_gather` | 0 | Ejecutar las consultas sin trabajadores paralelos para evitar multiplicar el presupuesto de memoria por proceso al comenzar. |
| `jit` | off | Evitar el costo de compilar expresiones durante las consultas cortas de factibilidad. |

Un cliente con un hash y un sort simultáneos podría usar unos 6 MiB para esas operaciones.
Cinco clientes con ese mismo patrón podrían usar unos 30 MiB, además de los 64 MiB del
búfer compartido, la memoria privada de los procesos, autovacuum y la caché del sistema.
Es un ejemplo de presupuesto. El número de nodos activos y el consumo real dependen del
plan. Estos valores se proponen para 3.6. La concurrencia definitiva se fijará durante el piloto.
El antecedente con PostgreSQL 18.4 registró temporales y OOM al combinar operadores,
trabajadores y sesiones. Ese hallazgo orienta la comprobación de planes y memoria en A.
[Recursos en PostgreSQL 17](https://www.postgresql.org/docs/17/runtime-config-resource.html) · [Conexiones](https://www.postgresql.org/docs/17/runtime-config-connection.html) · [Costo de JIT](https://www.postgresql.org/docs/17/jit-decision.html)

## Verificación en el paso 3.6

1. Confirmar el candidato ARM64 en APT y el acceso por Ethernet USB. Inventariar
   paquetes, procesos y puertos antes de instalar. Crear un clúster de ensayo con
   valores explícitos y registrar versión, origen y salida de `SHOW`.
2. Iniciar, insertar y consultar datos sintéticos, reiniciar el servidor y comprobar
   persistencia. Reutilizar los seis casos de MongoDB para contrastar Q1 y Q2 con
   SQL propio y sus salidas esperadas. Exportar `EXPLAIN (ANALYZE, BUFFERS)` fuera
   de las ventanas de medición para revisar filas, método de ordenamiento y temporales.
3. Capturar reposo y ventanas de Q1 y Q2 a 1 Hz con tiempos monotónicos. Registrar
   `MemAvailable`, RSS, OOM y flags térmicos. La suma de RSS de procesos `postgres`
   cuenta páginas compartidas por proceso. Para comparar memoria de ambos motores
   se debe tener en cuenta esa limitación y usar PSS como comprobación puntual si
   es necesario. Revisar procesos, puertos y paquetes al terminar.
   [Método de telemetría](../telemetry/README.md) · [Referencia de EXPLAIN](https://www.postgresql.org/docs/17/sql-explain.html)

La fase de factibilidad registra qué configuración inicia y ejecuta las consultas
después de reiniciar. El piloto ajustará memoria, concurrencia y umbrales a partir de
la evidencia con el dataset definitivo. [Plan de la etapa 3](../context/etapas/etapa-3.md)
