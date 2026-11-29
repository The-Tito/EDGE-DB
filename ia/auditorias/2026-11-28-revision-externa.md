# Auditoría · Revisión externa del reporte V1 (T-11, D-55)

Fecha: 2026-11-28. El alumno pidió a ChatGPT que leyera el PDF y señalara incoherencias. Claude Opus 5.5
contrastó cada observación con el reporte y los datos, y aplicó las que tenían evidencia (D-55). Antes
de la entrega, los pasajes nuevos se auditaron con las instrucciones de `.claude/agents/auditor-reporte.md`
(commits `623f5e1`, `f28d5be` y `490e646`).

## Resultado de la auditoría

24 afirmaciones · 17 respaldadas · 7 problemas. No había números escritos a mano en los pasajes nuevos.

| # | Pasaje | Problema | Corrección (`1e02c71`) |
|---|---|---|---|
| 1 | Campaña excluida | «Su exclusión no mejora los resultados» era falso: las corridas excluidas fueron más lentas, en 0,9 % en Q1 y 4,8 % en Q2 | Se dan las diferencias (`\ExclDifUno`, `\ExclDifDos`) junto a la diferencia entre motores en las mismas celdas (`\MotoresDifUno`, `\MotoresDifDos`) |
| 2 | Salto de PostgreSQL Q2 | «El límite fue de cómputo en un solo núcleo» exageraba: el núcleo ya estaba saturado con 50 000 visitas y eso no explica el factor de 3,9 | Se dice que las corridas fueron de cómputo en un núcleo con ambos volúmenes y que la causa del salto queda sin diagnosticar |
| 3 | Salto de PostgreSQL Q2 | La CPU de un núcleo se atribuía a la configuración sin registro de los ajustes efectivos del ensayo | Se cita la CPU por núcleo de `telemetria.csv` (`\CapPGDosNucleoCien`, `\CapPGDosRestoCien`), que se calcula en `nucleos_pg_dos()`, y se declara que el ensayo no registró los ajustes |
| 4 | Salto de PostgreSQL Q2 | «Descarta la microSD» citaba solo las lecturas | Se añade el máximo de escrituras (`\CapPGDosEscrituraCincuenta`) |
| 5 | RSS | La explicación de por qué RSS y la RAM disponible superan juntas la RAM se limitaba a PostgreSQL, y MongoDB también la supera | Se explica que RSS cuenta páginas de archivos que la RAM disponible también incluye, y luego el efecto de `shared_buffers` |
| 6 | Ventanas | Solo se excluía la comparación entre Q1 y Q2 | Se excluye también la comparación entre volúmenes |
| 7 | Glosario | `work_mem` se describía como asignación, y faltaba `shared_buffers` | `work_mem` se define como límite por operación y proceso (con `hash_mem_multiplier`), se agrega `shared_buffers` y se precisan P95, JSONB, TOAST y *top-N heapsort* |

## Lo que se confirmó sin cambios

- Cociente del P95 de PostgreSQL Q2 (3,9), RAM mínima, lecturas y CPU media, desde los `meta.json` del
  ensayo de capacidad.
- Medianas y conteos de la campaña excluida: todas sus corridas son de MongoDB con 1 000 visitas y un
  cliente.
- La referencia del OOM de MongoDB en el resumen (inicio del escalón de dos clientes) coincide con
  `kernel-recuperado.log` y con el párrafo de agotamiento de memoria.
- Objetivo de la introducción, coherente con el playbook §1–2 y M1–M5.
