# Piloto de Raspberry A

Se ejecutaron 16 celdas con tres repeticiones cada una, 24 corridas en
MongoDB y 24 en PostgreSQL. Los clientes estuvieron en la Mac y se
conectaron por Ethernet USB. Se probaron Q1 y Q2 en 1 000 visitas con un
cliente y en 50 000 visitas con 1, 2 y 5 clientes. Cada motor se montó
por separado. Se conservan los recibos, las series crudas por intento,
el CSV de 35 columnas por campaña y el resumen.
[Resumen](resumen.json) · [Recibos](recibos/) · [Procedimiento](../../../../runner/piloto/README.md)

Se cotejaron las 48 filas con la referencia de la etapa 4 y se recalcularon
P50, P95, P99 y throughput con las latencias crudas. Las corridas
terminaron sin OOM, reinicio ni avisos del firmware. Se verificó la
limpieza de los dos montajes.
[Limpieza MongoDB](mongo-limpieza.txt) · [Limpieza PostgreSQL](postgres-limpieza.txt)

El costo del muestreador se observó en una sola sesión por motor. Se
registra su uso directo de CPU y RSS durante la medición. Los resultados
de rendimiento describen ventanas cortas en Raspberry A. La prueba
carece de medición de temperatura ambiente.
[Propuesta derivada del piloto](../../../../protocol/decisiones/ADR-010-matriz-del-piloto.md)
