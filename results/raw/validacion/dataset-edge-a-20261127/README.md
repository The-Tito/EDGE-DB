# Equivalencia de Q1 y Q2 con el dataset formal en Raspberry A

Paso 4.5, 2026-11-27. Los clientes corrieron desde la Mac por túnel SSH sobre
Ethernet USB. Se usaron MongoDB 7.0.40 comunitario y PostgreSQL 17.12 de Debian,
uno a la vez. El orden de verificación fue 1 000, 10 000, 5 000, 25 000 y 50 000.
[Procedimiento](../../../../workloads/README.md) · [Manifiestos](../../../../dataset/manifiestos/)

## Evidencia por tamaño

Cada carpeta `visitas-N` contiene el registro de carga e ID verificados,
las salidas canónicas con sus planes de ejecución y la comparación de
los hashes entre motores. Además se contrastaron las salidas con un
cálculo independiente sobre el NDJSON en la Mac. La Mac se usó para
verificación funcional. Los planes corresponden a las consultas ejecutadas
en Raspberry A.

[Resumen de los cinco tamaños](resumen.json)

## Tamaño almacenado

Las cifras de carga contienen el tamaño que informó cada motor al
terminar la carga. Para el tamaño almacenado de referencia se consultó
de nuevo a cada motor después de sincronizar sus archivos. MongoDB usó
`fsync` sin bloqueo y se sumaron `storageSize` y `totalIndexSize` de
`collStats`. PostgreSQL usó `CHECKPOINT` y `pg_total_relation_size`, que
comprende la tabla, TOAST e índices. Las bases compartían el mismo volumen
dentro de cada montaje. Estas cifras se refieren a la colección o tabla y
sus índices. El tamaño completo de la instancia incluiría otros archivos,
como el registro de transacciones.
[MongoDB](mongo-espacio.json) · [PostgreSQL](postgres-espacio.json) ·
[MongoDB fsync](https://www.mongodb.com/docs/v7.0/reference/command/fsync/) ·
[PostgreSQL CHECKPOINT](https://www.postgresql.org/docs/17/sql-checkpoint.html)

La validación funcional se hizo con un cliente y una captura de planes
por tamaño. Quedan para el piloto la estabilidad con concurrencia, las
latencias reproducibles y la presión de memoria e I/O.
