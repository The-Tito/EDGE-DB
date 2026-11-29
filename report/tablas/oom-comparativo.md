| Motor | Visitas | `work_mem` | Clientes | Máximo activo observado | Respuestas | RAM mínima (MiB) | Resultado |
|---|---:|---:|---:|---:|---:|---:|---|
| MongoDB | 100000 | — | 1 | 1 | 8 | 25.02 | Completa |
| MongoDB | 100000 | — | 2 | 0 | 0 | 30.41 | Interrumpida (silencio de telemetría) |
| PostgreSQL | 100000 | 2 | 1 | 1 | 4 | 300.77 | Completa |
| PostgreSQL | 100000 | 2 | 2 | 2 | 4 | 295.21 | Completa |
| PostgreSQL | 100000 | 2 | 3 | 3 | 0 | 289.26 | Interrumpida |
| PostgreSQL | 100000 | 64 | 1 | 1 | 5 | 145.12 | Completa |
| PostgreSQL | 100000 | 64 | 2 | 2 | 0 | 146.30 | OOM global confirmado |
