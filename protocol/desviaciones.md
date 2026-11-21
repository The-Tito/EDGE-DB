# Desviaciones del playbook

Toda diferencia entre lo que pide el playbook y lo que hace este experimento se declara aquí, con su
motivo y su impacto. Ninguna se oculta: el reporte las cita. Una desviación importante tiene además su ADR
en `protocol/decisiones/`.

**Formato:** cada desviación tiene un ID `DV-xx`, el texto del playbook que no se sigue (con su §), lo que
se hace en su lugar, el motivo, el impacto en los resultados o en la comparabilidad, el ADR y su estado
(`vigente` o `retirada`, con fecha). Tiene un nodo con el mismo ID en `context/kg.json`.

| ID | Playbook | Qué se hace | Motivo | Impacto | ADR | Estado |
|---|---|---|---|---|---|---|
| DV-01 | §5: «Conservar el esquema lógico del experimento antecedente: `order_id`, `timestamp`, `customer` (incluida geolocalización), arreglo `items`, `payment` y `metadata`» | Esquema lógico de `visitas` (antecedente propio del alumno), con datos generados de nuevo. Las consultas usan los campos equivalentes por su papel en Q1 y Q2. **Sin geolocalización:** Q1 agrupa por año × medicamento en lugar de país × categoría | El antecedente de este alumno es `visitas`, no `orders`; respuesta del profesor del 2026-11-16 («Lógico…», EV-01). Inventar un campo de ubicación solo imitaría la letra del playbook (D-26) | Lo medido (desanidar, filtrar, calcular, agrupar, ordenar) es del mismo tipo y es igual para ambos motores, así que la comparación MongoDB–PostgreSQL no se afecta. Lo que cambia es el número de grupos de Q1: se mide y se reporta por tamaño de dataset. Los nombres de campo no coinciden con el playbook: la equivalencia definitiva se escribe en la etapa 4 (D-22) | ADR-001 | vigente (2026-11-21) |

Desviaciones previstas, por decidir en su etapa (no son desviaciones hasta que se decidan): versión de
MongoDB distinta de la del antecedente (A-06), tamaño de la caché de WiredTiger fijado a mano (A-06,
`context/analisis-inicial.md` §5.1), tiempos de warm-up, medición y cooldown (A-11) y exclusión de M5 si
no hay medidor de energía (S5).
