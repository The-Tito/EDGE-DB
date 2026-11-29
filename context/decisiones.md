# Registro de decisiones

Todas las decisiones del experimento, incluidas las menores, para que ninguna se pierda. Una decisión
importante o que afecta al método lleva además un ADR en `protocol/decisiones/` (columna «ADR»). Las
decisiones no se borran: si cambian, se marca la anterior como `reemplazada` y se agrega una nueva.

- **D-xx:** decisión tomada. **A-xx:** decisión abierta (se analiza en su etapa; ciclo en
  `context/plan-implementacion.md` §3 «Principios»).
- **Quién:** `alumno` (decide el alumno), `alumno (plan)` (propuesta del asistente aprobada con el plan),
  `asistente (declarada)` (detalle menor que decide el asistente y lo declara, `CLAUDE.md` §Cómo trabajar).
- Cada fila tiene su nodo en `context/kg.json` con el mismo ID. Buscar: `grep -n "| D-07 |" context/decisiones.md`.

## Tomadas

| ID | Fecha | Decisión | Quién | Estado | ADR / evidencia |
|---|---|---|---|---|---|
| D-01 | 2026-11-16 | Esquema lógico de `visitas` (Bariatría): `medicamentos[]` homogéneo, ~3 por visita | alumno | tomada | ADR-001; `protocol/evidencia/2026-11-16-respuesta-profesor-dataset.png` |
| D-02 | 2026-11-16 | Datos generados de nuevo; no se reutiliza el archivo de 500k del antecedente | alumno | tomada | ADR-001; misma evidencia que D-01 |
| D-03 | 2026-11-16 | Código reescrito para este contexto; el antecedente es referencia de método, no de archivos | alumno (plan) | tomada | ADR-003 (también `CLAUDE.md` §Reglas 1) |
| D-04 | 2026-11-16 | Q1 = P15 (medicación crónica por año y fármaco); Q2 = P14 (Top-1000 por IMC, visitas cerradas) | alumno (plan) | tomada | `context/plan-implementacion.md` §0 |
| D-05 | 2026-11-16 | Un motor instalado a la vez, instalación nativa sin Docker en la Pi | alumno (plan) | tomada | ADR-002 |
| D-06 | 2026-11-16 | Carga, telemetría externa y resultados en la Mac; en la Pi solo motor y muestreador | alumno (plan) | tomada | ADR-002 (también `CLAUDE.md` §Reglas 9) |
| D-07 | 2026-11-16 | Cifras de Docker o QEMU nunca se reportan como resultados (`entorno_prueba`) | alumno (plan) | tomada | ADR-003 |
| D-08 | 2026-11-16 | Reporte en LaTeX con tablas y figuras generadas desde los CSV | alumno (plan) | tomada | `context/plan-implementacion.md` §0 |
| D-09 | 2026-11-16 | Estructura del playbook §13 más carpetas de apoyo; trabajo individual | alumno | tomada | `protocol/bitacora.md` 2026-11-16 |
| D-10 | 2026-11-16 | Implementar todo con Claude Fable 5.2 | alumno | reemplazada por D-11 | `protocol/bitacora.md` 2026-11-16 |
| D-11 | 2026-11-16 | Trabajo paso a paso, con explicación y auditoría del alumno antes de avanzar | alumno | tomada | `CLAUDE.md` §Trabajo paso a paso |
| D-12 | 2026-11-19 | Etapa propia para buscar, medir y elegir el SO (T-13), antes del inventario | alumno | tomada | `protocol/bitacora.md` 2026-11-19 |
| D-13 | 2026-11-19 | Si MongoDB oficial no corre, analizar otros motores documentales solo como extensión etiquetada | alumno | tomada | `protocol/bitacora.md` 2026-11-19 |
| D-14 | 2026-11-19 | El SO con escritorio gráfico se descarta con argumentos, sin medirlo | alumno | tomada | `protocol/bitacora.md` 2026-11-19 |
| D-15 | 2026-11-21 | `HANDOFF.md` e `HISTORIAL.md` locales en la raíz (`.git/info/exclude`), no se versionan | alumno | tomada | `CLAUDE.md` §Sesiones |
| D-16 | 2026-11-21 | `context/` guarda la memoria de trabajo (plan, análisis, etapas, decisiones, grafo); `protocol/` conserva lo del playbook §13 | alumno | tomada | `context/README.md` |
| D-17 | 2026-11-21 | Grafo de conocimiento como índice ligero (`context/kg.json`); los documentos son la fuente de verdad | alumno | tomada | `context/README.md` |
| D-18 | 2026-11-21 | Cada etapa empieza con un análisis y un plan breve (`context/etapas/etapa-N.md`) aprobado por el alumno | alumno | tomada | `CLAUDE.md` §Trabajo paso a paso |
| D-19 | 2026-11-21 | Git flow con una rama por paso con entregable, un commit por implementación y PR tras la auditoría | alumno | tomada | `CLAUDE.md` §Git |
| D-20 | 2026-11-21 | Framework `pre-commit` para revisar antes de cada commit (descartados: hooks a mano y solo CI) | alumno (plan) | tomada | `context/etapas/etapa-0.md` §0.1 |
| D-21 | 2026-11-21 | Cuatro ADR por tema en la etapa 0 (dataset; arquitectura de ejecución; integridad de resultados; A-01); D-04 en la etapa 4 y D-08 en la etapa 6 | alumno | tomada | `context/etapas/etapa-0.md` §0.2 |
| D-22 | 2026-11-21 | `protocol/equivalencias-orders.md` se escribe en la etapa 4, cuando existan esquema y consultas | alumno | tomada | `context/etapas/etapa-0.md` §0.3 |
| D-23 | 2026-11-21 | Hook local `validar-kg` que revisa IDs, aristas y estados de `context/kg.json` | alumno | tomada | `context/etapas/etapa-0.md` §0.1 |
| D-24 | 2026-11-21 | `shellcheck` como hook `shellcheck-py` con versión fija, sin `brew` | alumno | tomada | `context/etapas/etapa-0.md` §0.1 |
| D-25 | 2026-11-21 | `validar-kg` corre con `python3` del sistema (`language: system`); `check-added-large-files` con 500 KB | asistente (declarada) | tomada | `protocol/bitacora.md` 2026-11-21, paso 0.1 |
| D-26 | 2026-11-21 | Sin geolocalización: no se inventa un campo de ubicación; Q1 agrupa por año × medicamento y se reporta el número de grupos por tamaño | alumno | tomada | ADR-001 |
| D-27 | 2026-11-21 | Cada corrida registra `hostname`, arquitectura y modelo de tarjeta en `meta.json`; el runner rechaza consolidar corridas que no vengan de la Raspberry | alumno | tomada | ADR-003 |
| D-28 | 2026-11-21 | Retirar la Pi simulada y QEMU (T-05 descartada); la factibilidad y el desarrollo se hacen contra la Raspberry (cierra A-01) | alumno | tomada | ADR-004 |
| D-29 | 2026-11-21 | A-04 se amplía a la **alimentación**: el alumno planea alimentar la Pi desde la Mac por el puerto «USB» y usar el mismo cable como conexión (Ethernet por USB); se analiza en la etapa 2 con `vcgencmd get_throttled` bajo carga | asistente (declarada) | tomada | `hardware/inventario.md` §Lo que falta |
| D-30 | 2026-11-21 | Excluir M5 (energía): sin medidor USB no se mide ni se estima el consumo; columnas de energía vacías; reversible si se consigue un medidor antes de la etapa 6 | alumno | tomada | DV-02 |
| D-31 | 2026-11-21 | Conexión por Wi-Fi (hotspot del celular, 2.4 GHz) durante las mediciones de la etapa 1, igual para los tres candidatos; alimentación desde la Mac. El Ethernet por USB se prueba en la etapa 2 | alumno | tomada | `context/etapas/etapa-1.md` §1.2 |
| D-32 | 2026-11-21 | 3 arranques de 10 min por candidato de SO, para separar la diferencia entre sistemas de la variación entre arranques | alumno | tomada | `context/etapas/etapa-1.md` §1.2 |
| D-33 | 2026-11-21 | Candidatos de SO: Raspberry Pi OS Lite 64, DietPi 64 y Ubuntu Server 26.04 LTS (alternativa oficial con otra pila, no por MongoDB); descartados con argumento: Debian oficial, Arch Linux ARM, Armbian, 64/32 bits mixto, Ubuntu 20.04 | alumno | tomada | `context/etapas/etapa-1.md` §1.1 |
| D-34 | 2026-11-21 | En la etapa 1 la Pi se alimenta desde la Mac por el micro-USB «PWR IN» (solo energía), para que el puerto de datos y el modo gadget no intervengan en la comparación de SO | alumno (aprobó la propuesta del asistente) | tomada | `protocol/sistema-operativo.md` §6.1 |
| D-35 | 2026-11-21 | Temperatura ambiente no medida en la etapa 1 (no hay instrumento); mitigación: los tres candidatos en la misma franja horaria y hora anotada. Para M4 (etapa 2 en adelante) se vuelve a analizar | alumno | tomada | `protocol/sistema-operativo.md` §6.1 |
| D-36 | 2026-11-26 | Cambio de agente: el experimento continúa con Codex por falta de límite semanal en Claude Code. Las reglas siguen en `CLAUDE.md`; `AGENTS.md` traduce a Codex los comandos, skills y agente de `.claude/`; el uso de cada agente se registra en `ia/` | alumno | tomada | `AGENTS.md`, `ia/modelos.md` |
| D-37 | 2026-11-26 | Usar GPT-6.2 Sol con esfuerzo medio para el trabajo diario y alto para análisis y decisiones, y GPT-6.2 Astra con esfuerzo alto para el trabajo difícil | alumno | tomada | `AGENTS.md`, `.codex/` |
| D-38 | 2026-11-26 | Para 1.3, medir en una sesión si es posible, o en la misma franja horaria si se reparte. Orden: Raspberry Pi OS Lite, DietPi y Ubuntu. Mantener la autoactualización inicial de DietPi, anotar la versión final y repetir el arranque si una actualización coincide con la medición | alumno | tomada | `protocol/sistema-operativo.md` §6.1–6.2 |
| D-39 | 2026-11-26 | Pausar `apt-daily.timer` y `apt-daily-upgrade.timer` en los tres arranques medidos de Ubuntu. Identificar el ajuste en la comparación A-02 y restaurar la configuración de arranque tras medir | alumno | tomada | `protocol/sistema-operativo.md` §6.2.1 |
| D-40 | 2026-11-26 | Elegir DietPi 10.9.3 arm64 por el margen de memoria disponible en reposo (cierra A-02) | alumno | tomada | ADR-005 |
| D-41 | 2026-11-26 | Mantener DietPi sin intercambio para la línea base en reposo de A-03. La política definitiva queda pendiente de la evidencia bajo carga | alumno (aprobó continuar con la propuesta del asistente) | tomada | `protocol/sistema-operativo.md` §8 |
| D-42 | 2026-11-26 | Adoptar el muestreador a 1 Hz en tmpfs para Fase 0 y piloto. Verificar el RSS del motor y el costo bajo carga en el piloto | alumno (revisó y pasó al paso 2.5) | tomada | `telemetry/overhead.md` |
| D-43 | 2026-11-26 | Usar Ethernet USB directo para Fase 0 sin depender del hotspot. La Mac alimenta la Raspberry A por el mismo cable. Medir el desfase antes de la corrida | alumno (solicitó prescindir del hotspot) | tomada | `telemetry/conexion.md` |
| D-44 | 2026-11-27 | Adoptar MongoDB 7.0.40 comunitario para el piloto en Raspberry A con OpenSSL 1.1 limitado al proceso (cierra A-06) | alumno | tomada | ADR-006 |
| D-45 | 2026-11-27 | Adoptar PostgreSQL 17.12 de Debian y la configuración ensayada como punto de partida del piloto (cierra A-08) | alumno | tomada | ADR-007 |
| D-46 | 2026-11-27 | Generar subconjuntos progresivos anidados por paciente con cortes exactos y semilla fija (cierra A-09) | alumno | tomada | ADR-008 |
| D-47 | 2026-11-27 | Mantener Top-1000 de visitas cerradas de 2026 UTC en ambos motores (cierra A-10) | alumno | tomada | ADR-009 |
| D-48 | 2026-11-27 | Fijar la matriz de Raspberry A en 16 celdas con cinco repeticiones válidas por celda. Usar calentamiento común, ventanas por tamaño y consulta, y control térmico con la Pi encendida y sin intercambio (cierra A-11) | alumno (indicó continuar tras la validación) | tomada | ADR-010 |
| D-49 | 2026-11-28 | Medir el OOM global de Raspberry A con un proceso sintético y escalones de RAM anónima | alumno solicitó el ensayo, el agente definió el montaje | tomada | `report/oom-sintetico.md` |
| D-50 | 2026-11-28 | Presentar la ocupación de MongoDB de la matriz como medición previa al checkpoint de WiredTiger, sin compararla con PostgreSQL, y dejar pendiente medirla tras un checkpoint | alumno (aprobó la corrección de la revisión de la V1) | reemplazada por D-51 | `report/main.tex` |
| D-51 | 2026-11-28 | Presentar la ocupación de ambos motores con la medición posterior a la sincronización de la validación (paso 4.5: `fsync` en MongoDB, `CHECKPOINT` en PostgreSQL), que usa los mismos subconjuntos que la matriz (SHA-256 idénticos), y compararla entre motores; ya no hay acceso a la Pi para medir de nuevo | alumno | tomada | `results/raw/validacion/dataset-edge-a-20261127/` |
| D-52 | 2026-11-28 | Declarar en el reporte solo la Raspberry A, la única asignada al alumno, sin mencionar la Raspberry B; el diseño cruzado de disipadores queda fuera del alcance (cierra A-12) | alumno (indicación del profesor) | tomada | `report/main.tex` (M4) |
| D-53 | 2026-11-28 | Quitar del reporte la mención del gobernador de frecuencia: el profesor lo mide por separado | alumno (indicación del profesor) | tomada | `report/main.tex` (firmware y frecuencia) |
| D-54 | 2026-11-28 | Nombrar en el reporte «la placa» en lugar de «Raspberry A»: la etiqueta solo tiene sentido frente a la B, que quedó fuera (D-52). La sección 2 la identifica una vez como la Raspberry A del playbook entregada por el profesor y como `edge-a` en los archivos | alumno | tomada | `report/main.tex` |
| D-55 | 2026-11-28 | Atender la revisión externa del reporte V1 con evidencia existente: acotar con telemetría el salto de PostgreSQL Q2 entre 50 000 y 100 000 visitas (cómputo en un núcleo, sin límite de memoria ni de microSD), comparar la campaña excluida con la matriz final, precisar el evento de referencia del OOM de MongoDB en el resumen, aclarar RSS y ventanas, y agregar objetivo y glosario. Sin hipótesis formal ni marco teórico, que las instrucciones del profesor no piden | alumno | tomada | `report/main.tex`, `report/generar.py` |
| D-56 | 2026-11-28 | Preparar el repositorio para hacerlo público: licencia MIT para el código y CC BY 4.0 para reporte, documentación y datos; `CITATION.cff`; README de presentación; borrar las ramas ya fusionadas en `develop`; el release a `main` se hace al cerrar T-11 y T-12; la captura del chat con el profesor y el playbook se publican solo si el profesor lo autoriza | alumno | tomada | `README.md`, `LICENSE`, `LICENSE-docs.md`, `CITATION.cff` |
| D-57 | 2026-11-28 | Cerrar T-12 sin acceso a la Pi: runbook construido con lo que se ejecutó, con script y evidencia por paso, tiempos tomados de los registros, comandos verificados en la Mac y una lectura en frío; se declara que no se volvió a ensayar en la placa. Reemplaza el criterio del plan (ensayo de punta a punta) | alumno | tomada | `context/etapas/etapa-6.md` §6.5 |
| D-58 | 2026-11-28 | Cerrar T-04 y T-13 sin `provision/bootstrap.sh`, `configurar.sh` ni el script de ajustes del SO que pedía el plan: sus criterios principales se cumplieron con evidencia, y sin acceso a la Pi esos scripts no se pueden probar. Los pasos quedan en el runbook marcados como [sin registro] o [propuesta] | alumno | tomada | `protocol/runbook-dia-pi.md` |
| D-59 | 2026-11-28 | Política del SO aplicada en toda la matriz: sin swap ni zram, 16 MiB de GPU y los servicios de la instalación mínima de DietPi, igual para ambos motores (cierra A-03) | alumno | tomada | `protocol/sistema-operativo.md` §8, D-41 |
| D-60 | 2026-11-28 | Dejar fuera del alcance el motor documental alternativo: MongoDB 7.0.40 fue viable en la placa (cierra A-07) | alumno | tomada | ADR-006 |
| D-61 | 2026-11-28 | Entregar un CSV único de mediciones (playbook §12.1): `runner/exportar_csv.py` une los `matriz.csv` de la campaña en `results/processed/edge-a-20261127-v2.csv`, con la cabecera validada contra las 35 columnas de §12.2 y sin duplicados | alumno | tomada | `results/processed/` |
| D-62 | 2026-11-28 | Preparar el reporte para la entrega final: la portada dice «Entrega final · versión 1.0.3», se retira la frase de revisión pendiente y todos los enlaces apuntan a la etiqueta `v1.0.3` en vez de a `develop` | alumno | tomada | `report/main.tex` |

## Abiertas

Se analizan en el paso indicado del plan (`context/plan-implementacion.md` §3) y se cierran con una
decisión del alumno y su ADR; entonces pasan a «Tomadas» con un nuevo D-xx que cite el A-xx.

| ID | Decisión | Se analiza en | Depende de |
|---|---|---|---|
| ~~A-01~~ | ¿Se retira la Pi simulada y QEMU (T-05)? **Cerrada el 2026-11-21 por D-28 (ADR-004): sí** | 0.2 | — |
| ~~A-02~~ | DietPi 10.9.3 arm64. Cerrada por D-40 (ADR-005) | 1.1–1.4 | — |
| ~~A-03~~ | Ajustes del SO: sin swap ni zram, GPU de 16 MiB y servicios de la instalación mínima. Cerrada por D-59 | 1.5–1.6 | A-02 |
| ~~A-04~~ | Ethernet USB directo y alimentación desde la Mac para la Fase 0. Medir el desfase por USB. Cerrada por D-43 | 2.5 | — |
| ~~A-05~~ | Muestreador a 1 Hz en tmpfs para Fase 0 y piloto. Cerrada por D-42 | 2.4 | — |
| ~~A-06~~ | MongoDB 7.0.40 comunitario para el piloto. Cerrada por D-44 (ADR-006) | 3.1–3.3 | A-02 |
| ~~A-07~~ | Motor documental alternativo: fuera del alcance porque MongoDB fue viable. Cerrada por D-60 | 3.4 | A-06 |
| ~~A-08~~ | PostgreSQL 17.12 de Debian y configuración inicial del piloto. Cerrada por D-45 (ADR-007) | 3.5–3.6 | A-02 |
| ~~A-09~~ | Subconjuntos anidados por paciente (1k–50k). Cerrada por D-46 (ADR-008) | 4.1 | — |
| ~~A-10~~ | Se mantiene Top-1000 para 2026 UTC. Cerrada por D-47 (ADR-009) | 4.3 | A-09 |
| ~~A-11~~ | Alcance y parámetros de la matriz de Raspberry A fijados por D-48 (ADR-010) | 5.3 (piloto) | A-06, A-08 |
| ~~A-12~~ | Fuera de alcance: el reporte caracteriza solo la Raspberry A asignada al alumno. Cerrada por D-52 | 6.4 | — |
