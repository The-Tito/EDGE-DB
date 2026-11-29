# Equivalencia de Q1 y Q2 entre el playbook y visitas

T-07, D-22 y DV-01. La adaptación conserva las operaciones del playbook y
usa el esquema del antecedente propio del alumno.
[Playbook §6](EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf) ·
[ADR-001](decisiones/ADR-001-dataset-visitas.md) ·
[ADR-009](decisiones/ADR-009-top-1000.md)

| Operación | Playbook | Experimento con visitas |
|---|---|---|
| Q1 · desanidar | `items[]` | `medicamentos[]` |
| Q1 · filtrar | `price > 50` | `duracion_dias >= 60` |
| Q1 · calcular | `qty × price` | `dosis_mg × tomas_por_dia` |
| Q1 · agrupar y resumir | País y categoría | Año UTC y fármaco, con suma, promedio y conteo |
| Q2 · filtrar | Órdenes completadas y rango de fechas | Visitas cerradas en 2026 UTC, con límite inferior incluido y superior excluido |
| Q2 · ordenar | `payment.final_total` descendente | `resumen.imc` numérico descendente, con desempate por ID ascendente |
| Q2 · limitar | Top-1000 | Hasta 1 000 visitas en el orden indicado |

MongoDB usa fecha BSON. PostgreSQL conserva el documento en JSONB y genera
columnas para el ID, el estado y la fecha ISO UTC con colación `C`. Ambos
usan un índice compuesto para estado y fecha. El IMC queda sin índice.
El periodo aprobado en A-10 y la agrupación por año usan UTC.
La prueba de equivalencia exige el mismo dataset y compara resultados canónicos.
Las consultas se pueden inspeccionar en [workloads/](../workloads/).

La prueba de 4.5 en Raspberry A cotejó ambos resultados para los cinco
tamaños candidatos. Cada tamaño tiene sus planes y hashes. El tamaño de
10 000 es el primero que excluye candidatas de la salida de Q2.
[Validación con el dataset formal](../results/raw/validacion/dataset-edge-a-20261127/)
