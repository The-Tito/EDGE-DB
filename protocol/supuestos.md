# Supuestos del playbook

El playbook plantea supuestos que, según el profesor, «deben revisarse, confirmarse y documentarse antes
de empezar la prueba» (`protocol/README.md` §Fuentes). Aquí está cada uno con su estado, cómo se verifica,
en qué etapa del plan (`context/plan-implementacion.md` §3) y con qué evidencia.

**Estados:** `por_verificar` · `confirmado` · `refutado` · `resuelto` (lo resuelve una decisión) ·
`falso_por_diseno` (se sabe falso y se mitiga). **Responsable:** el alumno (trabajo individual); la columna
«Etapa» indica la tarea donde se verifica. Origen del análisis: `context/analisis-inicial.md` §4.

Cada cambio de estado se anota aquí con su fecha y evidencia, en la bitácora y en `context/kg.json`.

| ID | Supuesto | Estado | Cómo se verifica | Etapa | Evidencia | Relacionado |
|---|---|---|---|---|---|---|
| S1 | MongoDB corre en el ARM64 de la Pi Zero 2 W | por_verificar | En la Pi: descargar cada binario candidato, `mongod --version`, arranque, inserción, consulta, apagado y persistencia (§7). Riesgo alto: los binarios oficiales desde la 5.0 piden ARMv8.2-A y el Cortex-A53 es ARMv8.0 (`context/analisis-inicial.md` §5.1) | 3 · 3.1–3.3 (T-14) | Pendiente: registro de factibilidad | A-06, A-07, ADR-002 |
| S2 | 512 MB alcanzan para el SO, el motor y la carga | por_verificar | Memoria disponible del SO en reposo (protocolo 1.2); RSS del motor en reposo y bajo Q1/Q2. Se confirma si cada motor completa Q1 y Q2 con 1 000 documentos y 1 cliente sin que el kernel mate procesos por falta de memoria (OOM) | 1 · 1.3 y 3 · 3.x | Parcial (2026-11-26). Mediana de 405.0 MiB disponibles en la [línea base de un arranque](../results/raw/analisis/so/ajustes/dietpi-sin-swap/dietpi-arranque1/muestras.csv) de DietPi 10.9.3 sin intercambio (D-41). Falta medir con los motores | A-02, A-03, ADR-002 |
| S3 | Las dos tarjetas son equivalentes salvo el disipador | falso_por_diseno | No se puede verificar: el efecto del disipador queda confundido con la identidad de la tarjeta. Se mitiga con diseño cruzado (intercambiar disipadores y repetir, playbook §4) y se identifica cada unidad (número de serie de `/proc/cpuinfo`) | 6 · 6.4 | Pendiente: inventario de cada unidad (T-03) | A-12, M4 |
| S4 | Los disipadores se pueden intercambiar | por_verificar | Inspección física: tipo de fijación (adhesivo térmico o tornillos) y si se puede retirar sin dañarlo; foto en `hardware/fotos/` | 2 · inventario (T-03) | Parcial (2026-11-21): el disipador de A es una carcasa metálica que se fija con **tornillos**, con almohadilla térmica y placa de cobre (`hardware/inventario.md` HW-02). Falta saber si la almohadilla y el cobre se reutilizan sin dañarse y si existe la Raspberry B | A-12 |
| S5 | Hay un medidor USB de energía | refutado | Confirmar con el alumno si lo tiene; registrar modelo, precisión y frecuencia de muestreo (§10). Si no hay medidor, M5 se excluye y se declara (no se estima el consumo) | 1 · 1.0 (material) | 2026-11-21: **no hay medidor USB** y el alumno no puede conseguirlo por ahora; tiene un multímetro, que sirve para verificar voltaje pero no para registrar energía (HW-08). M5 excluida (DV-02, D-30); se reabre si consigue uno | M5, DV-02 |
| S6 | Mismo SO, microSD y fuente en ambas tarjetas | por_verificar | Inventario (T-03): modelo de microSD, hash de la imagen del SO, fuente (voltaje y amperaje) y cable de cada tarjeta. Tarjeta A: microSD ADATA microSDHC 32 GB, UHS-I, V10, A1 (falta el número de modelo del empaque). Tarjeta B: sin información | 1 · 1.0 y 2 · inventario | Parcial (2026-11-26). MicroSD de A identificada por código `471321846192`, con capacidad detectada de 31.27 GB y prueba de E/S registrada en HW-03. La alimentación se comprobará en A-04. B sin información | A-02, A-04, A-12 |
| S7 | El esquema del antecedente es `orders` | resuelto | Se usa el esquema lógico de `visitas`, el antecedente propio, con datos generados de nuevo | 0 · 0.2 | ADR-001, EV-01 | D-01, D-02, DV-01 |
| S8 | Los tamaños de 1 000 a 50 000 documentos son adecuados | por_verificar | El piloto fija hasta dónde se puede escalar de forma estable y reproducible (playbook §5) | 4 · 4.1 y 5 · 5.3 | Pendiente | A-09, A-11, M1 |
| S9 | Tiempos de warm-up, medición y cooldown | por_verificar | No se trasladan los 60/300/60 s del experimento en la nube; se fijan con el piloto (§8) y se guardan en `runner/config.yaml` | 5 · 5.3 | Pendiente | A-11 |
| S10 | Q2 estresa memoria e I/O | por_verificar | El Top-1000 se resuelve con un ordenamiento top-N que mantiene ~1 000 filas; con 1 000 documentos ni siquiera hay 1 000 candidatos. Medir cuántas filas entran al ordenamiento (plan de ejecución de cada motor) en cada tamaño | 4 · 4.3 | Pendiente | A-10, ADR-001 |
