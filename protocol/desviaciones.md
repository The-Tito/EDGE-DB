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
| DV-02 | §1 (M5) y §10: «Para energía, utilizar medidor USB externo y registrar modelo, precisión y frecuencia de muestreo. Integrar potencia en el tiempo» | **M5 se excluye**: no se reporta energía por corrida ni por 1 000 documentos. No se estima el consumo a partir de otras métricas | El alumno no tiene medidor USB y no puede conseguirlo por ahora (2026-11-21). Un multímetro da lecturas sueltas de voltaje, no potencia registrada en el tiempo (HW-08) | Se responden M1 a M4; el reporte declara que M5 no se midió y por qué. Las columnas `power_w_mean`, `energy_wh` y `energy_j_per_1000_docs` del CSV §12.2 quedan vacías (no en cero). **Reversible:** si se consigue un medidor antes de la matriz final (etapa 6), se retira esta desviación | — (D-30) | vigente (2026-11-21) |

Desviaciones previstas, por decidir en su etapa (no son desviaciones hasta que se decidan): versión de
MongoDB distinta de la del antecedente (A-06), tamaño de la caché de WiredTiger fijado a mano (A-06,
`context/analisis-inicial.md` §5.1) y tiempos de warm-up, medición y cooldown (A-11).
