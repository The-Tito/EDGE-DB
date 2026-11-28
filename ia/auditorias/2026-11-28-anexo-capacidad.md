# Revisión técnica del anexo de capacidad

La revisión independiente comprobó los conteos y las seis métricas del cuadro principal contra las matrices físicas, recalculando medianas y cuartiles inclusivos. Las 39 filas coincidieron al redondeo publicado.

| Observación | Cambio incorporado |
|---|---|
| El timeout de MongoDB admite varias causas. | Se identificó el error del cliente y se acotó la interpretación a los niveles ensayados. |
| Comparar recursos entre montajes mezcla concurrencia y volumen. | Se contrastaron los niveles de volumen dentro del montaje reanudado, con un cliente. |
| P99 depende del número de respuestas. | La tabla complementaria incluye P99, rango de respuestas y desglose de fallos e interrupciones por condición. |
| Dos cancelaciones de PostgreSQL Q1 se produjeron antes de ejecutar la consulta medida. | El anexo identifica la fase de preparación y distingue carga verificada de volumen consultado. |

[Anexo](../../report/anexo-capacidad.md) · [Tablas generadas](../../report/tablas/capacidad.md) · [Evidencia física](../../results/raw/capacidad/edge-a-20261127)
