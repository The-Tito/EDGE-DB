# Bitácora del experimento

Registro cronológico de cada paso: qué se hizo, qué resultó, qué se decidió y dónde está la evidencia.
Incluye errores y alternativas descartadas. Lo más reciente va al final.

Formato: **fecha — paso** · Resultado · Decisión · Evidencia.

---

## 2026-11-15 — Análisis del playbook y del antecedente
- **Resultado:** análisis con lo que se pide, diferencias con el experimento anterior (Docker/cgroups en
  Mac), supuestos S1–S10 y riesgos. El riesgo principal es S1: los binarios oficiales de MongoDB ≥ 5.0
  exigen ARMv8.2-A y el Cortex-A53 de la Zero 2 W es ARMv8.0.
- **Evidencia:** `context/analisis-inicial.md`.

## 2026-11-16 — microSD de la tarjeta A
- **Resultado:** comprada el 2026-11-08: ADATA microSDHC 32 GB, UHS-I, Class 10, V10, A1.
- **Pendiente:** número de modelo del empaque y la misma tarjeta para la Raspberry B.
- **Evidencia:** `hardware/README.md`.

## 2026-11-16 — Dataset: consulta al profesor
- **Resultado:** respuesta «Lógico… tenemos unos datos, los metemos en la bd luego consultamos».
- **Decisión (alumno):** esquema lógico de `visitas` (Bariatría), datos generados de nuevo. Motivos:
  es el antecedente propio, su forma cumple lo que piden Q1 y Q2, diferencia la entrega de las demás y da
  una motivación de cómputo de borde más fuerte (clínica pequeña, datos de salud locales) para una posible
  publicación.
- **Alternativas descartadas:** `orders` del playbook (cumple la letra, pero es el mismo dataset que el
  resto del grupo y su motivación en el borde es débil); un caso nuevo (contradice «conservar el esquema»).
- **Evidencia:** `protocol/README.md` §Fuentes; `protocol/evidencia/2026-11-16-respuesta-profesor-dataset.png`.

## 2026-11-16 — Plan y metodología
- **Resultado:** plan de implementación (T-01 a T-12), reglas del proyecto (`CLAUDE.md`) adaptadas de la
  metodología del alumno en otro proyecto (sesiones con HANDOFF/HISTORIAL, git flow, Conventional
  Commits, sin coautoría de IA), comandos `/retomar` y `/cerrar`, agente `auditor-reporte`, skills
  `factibilidad-motor` y `registro-ia`.
- **Decisión (alumno):** estructura de carpetas del playbook §13 más `ia/`, `provision/` y `simulator/`
  (descartadas: carpetas numeradas por fase y estructura de paquete de Python). Trabajo individual.
  Implementación con Claude Fable 5.2.
- **Evidencia:** `context/plan-implementacion.md`, `CLAUDE.md`, `.claude/`.

## 2026-11-16 — Cambio de modo de trabajo
- **Decisión (alumno):** se descarta implementar todo con Claude Fable 5.2. El experimento se construye
  paso a paso, con explicación de cada paso y auditoría del alumno antes de avanzar, para aprenderlo y
  poder defenderlo.
- **Consecuencia:** nueva sección «Trabajo paso a paso» en `CLAUDE.md`; el plan y el HANDOFF ya no
  mencionan un ejecutor automático; cada tarea cerrada deja preguntas «Para defender» en la bitácora.
- **Evidencia:** `CLAUDE.md`, `protocol/HANDOFF.md`, `ia/modelos.md`.

## 2026-11-19 — Raspberry A disponible y plan por etapas
- **Resultado:** el alumno tiene la Raspberry A (con disipador). Plan de acción en 7 etapas (0 a 6) en
  `context/plan-implementacion.md` §3.
- **Decisión (alumno):** agregar una etapa propia para **buscar, medir y elegir el sistema operativo**
  (T-13): con o sin entorno gráfico, solo terminal, distribuciones mínimas o una versión ajustada para
  mejor rendimiento. Va antes del inventario porque la línea base depende del SO.
- **Propuesta pendiente:** retirar la Pi simulada y QEMU (T-05); se decide en un ADR de la etapa 0.
- **Evidencia:** `context/plan-implementacion.md` (T-13 y §3), `protocol/HANDOFF.md`.

## 2026-11-19 — Planeación completa por etapas
- **Resultado:** plan paso a paso en 7 etapas (0 a 6) con 12 decisiones abiertas (A-01 a A-12), cada una
  con su ciclo de análisis: opciones → criterios → medición → comparación → recomendación → decisión del
  alumno → ADR. Nueva tarea T-14 (MongoDB y alternativas documentales).
- **Decisiones (alumno):** si MongoDB oficial no corre, se analizan también **otros motores documentales**
  (p. ej., FerretDB), solo como extensión etiquetada y sin sustituir a MongoDB; el SO con escritorio
  gráfico se **descarta con argumentos, sin medirlo**.
- **Evidencia:** `context/plan-implementacion.md` §3, T-13 y T-14; `protocol/HANDOFF.md`.

## 2026-11-21 — Metodología de sesiones con HANDOFF e HISTORIAL locales
- **Resultado:** `HANDOFF.md` (solo lo vigente, ~120 líneas como máximo) e `HISTORIAL.md` (lo que dejó de
  ser vigente) pasan de `protocol/` a la raíz del repo como archivos locales, excluidos en
  `.git/info/exclude` y retirados del control de versiones con `git rm --cached`. Se actualizaron
  `/retomar` y `/cerrar` (verificación con `git` y `gh`, orden de fusión de los PR, recomendación en cada
  decisión pendiente, secciones `## Sesión AAAA-MM-DD: tema` en el historial) y `CLAUDE.md` §Sesiones con
  la regla de lectura económica (`grep -n` y lectura por rango).
- **Decisiones (alumno):** moverlos a la raíz y excluirlos, en lugar de dejarlos en `protocol/` o seguir
  versionándolos; trabajar en una rama nueva (`feature/T-01-sesiones`) en vez de la ya fusionada.
- **Alternativa descartada:** `.gitignore`, porque la exclusión es una preferencia local de trabajo y no
  una regla del repositorio.
- **Evidencia:** `.claude/commands/retomar.md`, `.claude/commands/cerrar.md`, `CLAUDE.md` §Sesiones. La
  última copia versionada del HANDOFF es `0d45c69:protocol/HANDOFF.md`.

## 2026-11-21 — Análisis por etapa, commits por implementación y carpeta `context/`
- **Resultado:** nueva carpeta `context/` (memoria de trabajo versionada) con el plan y el análisis
  inicial movidos desde `protocol/` (`git mv`, conservan su historial), un registro de **todas** las
  decisiones (`context/decisiones.md`, D-01 a D-19 y A-01 a A-12) y un grafo de conocimiento
  (`context/kg.json`, 63 nodos y 48 aristas) consultable con `jq`. `CLAUDE.md` y los comandos de sesión
  incorporan las reglas.
- **Decisiones (alumno):** D-16 `context/` como memoria de trabajo y `protocol/` solo con lo del
  playbook §13; D-17 grafo como índice ligero (los documentos siguen siendo la fuente de verdad); D-15
  HANDOFF/HISTORIAL se quedan locales en la raíz; D-18 cada etapa empieza con un análisis y plan breve
  aprobado; D-19 rama por paso, un commit por implementación y PR tras la auditoría.
- **Alternativas descartadas:** mover también ADR, bitácora y supuestos a `context/` (se sale de la
  estructura del playbook §13 y sería una desviación); grafo completo con el contenido de los documentos
  (duplica la información y se desincroniza); versionar el HANDOFF en `context/`.
- **Nota:** las decisiones previas (D-09 a D-14) se reconstruyeron desde esta bitácora; D-10 (implementar
  con Fable 5.2) queda como `reemplazada` por D-11, no se borra.
- **Evidencia:** `context/README.md`, `context/decisiones.md`, `context/kg.json`, `CLAUDE.md`
  §Trabajo paso a paso y §Git.

## 2026-11-21 — Análisis y plan de la etapa 0
- **Resultado:** `context/etapas/etapa-0.md` con el objetivo, el análisis de los pasos 0.1 a 0.3 (opciones
  y criterios), los riesgos, el plan por ramas y los criterios de cierre de la etapa.
- **Decisiones (alumno):** D-20 framework `pre-commit`; D-21 cuatro ADR por tema; D-22
  `equivalencias-orders.md` pasa a la etapa 4; D-23 hook `validar-kg`; D-24 `shellcheck-py`. A-01 sigue
  abierta (recomendación preliminar: retirar la Pi simulada y QEMU), se decide con ADR-004.
- **Alternativas descartadas:** hooks de git a mano (no se versionan) y solo CI (revisa cuando el secreto
  ya está en GitHub); un ADR por cada D-01 a D-08.
- **Evidencia:** `context/etapas/etapa-0.md`, `context/decisiones.md` (D-20 a D-24).

## 2026-11-21 — Paso 0.1: pre-commit
- **Resultado:** `pre-commit` 4.7.0 (`brew`) y `.pre-commit-config.yaml` con versiones fijas verificadas
  en GitHub (al menos dos semanas de publicadas): `pre-commit-hooks` v6.0.0, `gitleaks` v8.30.1,
  `ruff-pre-commit` v0.17.4 (se descartaron v0.17.5 y v0.17.6 por recientes) y `shellcheck-py` v0.11.0.1.
  Hook local `validar-kg` (`context/validar_kg.py`): IDs únicos y con el formato de su tipo, estados
  válidos y aristas que apuntan a nodos existentes. `pre-commit run --all-files` pasó limpio sin
  modificar archivos.
- **Verificación (tres intentos de commit, todos rechazados, `HEAD` sin cambios):** (1) llave SSH ed25519
  falsa generada para la prueba → `detect-private-key` y `gitleaks` (`private-key`); (2) token con
  formato de GitHub y caracteres aleatorios → `gitleaks` (`github-pat`); (3) arista hacia un nodo
  inexistente (`A-99`) en `kg.json` → `validar-kg`. Los archivos de prueba se borraron.
- **Decisión menor (asistente, declarada):** `validar-kg` corre con `language: system` y `python3` de la
  Mac (solo biblioteca estándar, sin entorno extra); `check-added-large-files` con el límite por omisión
  de 500 KB (el archivo más grande del repo, el playbook, pesa 185 KB).
- **Evidencia:** `.pre-commit-config.yaml`, `context/validar_kg.py`, `CLAUDE.md` §Comandos.

## 2026-11-21 — T-01 cerrada
- **Resultado:** criterios de T-01 cumplidos: estructura del repositorio, `CLAUDE.md`, `.claude/`, `ia/` con
  las entradas desde 2026-11-15, `context/` y pre-commit verificado (PR #6).
- **Confirmación del alumno:** 2026-11-21, «sí, cierra T-01».
- **Para defender:**
  1. *¿Por qué pre-commit y no una revisión en GitHub Actions?* Porque un secreto que llega a un commit
     queda en el historial; si llega al remoto hay que rotarlo. pre-commit lo detiene en la Mac antes de
     que exista el commit (prueba: llave SSH y token falsos rechazados, `HEAD` sin cambios).
  2. *¿Qué garantiza que el grafo de conocimiento no se contradiga con los documentos?* Que es un índice
     (id, estado y dónde leer), no una copia del contenido, y que `validar-kg` rechaza IDs repetidos,
     estados inválidos y aristas hacia nodos inexistentes en cada commit.
  3. *¿Cómo se demuestra el uso de IA en el proyecto?* `ia/modelos.md` (modelo y periodo),
     `ia/registro-prompts.md` (cada petición relevante y su revisión) y `.claude/` versionado; los
     commits no llevan coautoría de IA por regla del alumno.

## 2026-11-21 — Paso 0.2: ADR esenciales y A-01
- **Resultado:** cuatro ADR aceptados en `protocol/decisiones/`: ADR-001 dataset `visitas` con datos
  regenerados (D-01, D-02); ADR-002 arquitectura de ejecución, un motor a la vez y nativo, con carga y
  telemetría desde la Mac (D-05, D-06); ADR-003 integridad de resultados y código propio (D-03, D-07);
  ADR-004 retiro de la Pi simulada y QEMU. `simulator/` eliminado y los criterios de cierre de T-03, T-04,
  T-06, T-08, T-09 y T-12 pasan a verificarse en la Raspberry A.
- **Decisiones (alumno):** D-26 no inventar un campo de ubicación: Q1 agrupa por año × medicamento y se
  reportará el número de grupos por tamaño de dataset; D-27 el runner rechaza consolidar corridas que no
  vengan de la Raspberry (`hostname` y modelo en `meta.json`); **D-28 cierra A-01: se retira T-05**.
- **Revisión del alumno:** pidió que se explicara qué se aprueba en un ADR y la tabla de equivalencia; a
  partir de eso la tabla de ADR-001 se reorganizó por lo que hace cada consulta (Q1 y Q2 del playbook §6)
  y se aclaró que la geolocalización solo era la clave de agrupación de Q1 (DV-01). Al releer Q2 se
  corrigió una apreciación previa del asistente: `payment` → `resumen.imc` y `metadata` → `estado` sí
  tienen equivalencia por su papel en la consulta.
- **Alternativas descartadas:** `orders`, un caso nuevo o reutilizar el archivo del antecedente (ADR-001);
  Docker en la Pi, ambos motores instalados o cliente en la Pi (ADR-002); citar cifras de ensayo «como
  referencia» o adaptar el código del antecedente (ADR-003); conservar QEMU o ambas (ADR-004).
- **Evidencia:** `protocol/decisiones/ADR-001` a `ADR-004`, `context/decisiones.md` (D-26 a D-28).

## 2026-11-21 — Paso 0.3: supuestos y desviaciones
- **Resultado:** `protocol/supuestos.md` con S1–S10: estado, cómo se verifica (con criterio concreto),
  etapa del plan, evidencia y decisiones relacionadas. Estados: S7 `resuelto` (ADR-001), S3
  `falso_por_diseno` (se mitiga con diseño cruzado, A-12), los demás `por_verificar`.
  `protocol/desviaciones.md` con su formato y **DV-01** (dataset `visitas`, sin geolocalización), más la
  lista de desviaciones previstas que aún no se deciden (versión de MongoDB, caché de WiredTiger, tiempos,
  M5 sin medidor).
- **Decisión menor (asistente, declarada):** el responsable de cada supuesto es el alumno (trabajo
  individual); la columna «Etapa» indica dónde se verifica, que es lo que pide el cierre de T-02 («dueño y
  forma de verificarse»).
- **Evidencia:** `protocol/supuestos.md`, `protocol/desviaciones.md`, nodos S1–S10 y DV-01 en
  `context/kg.json`.

## 2026-11-21 — T-02 y etapa 0 cerradas
- **Resultado:** criterios de la etapa 0 cumplidos (`context/etapas/etapa-0.md`): pre-commit verificado,
  ADR-001 a ADR-004 aceptados, A-01 cerrada (D-28), `supuestos.md` y `desviaciones.md` con DV-01, grafo al
  día. `equivalencias-orders.md` pasó a la etapa 4 (D-22).
- **Confirmación del alumno:** 2026-11-21, «sí, cierra T-02 y la etapa 0».
- **Para defender:**
  1. *¿Por qué no usaste el dataset `orders` del playbook?* El playbook pide el esquema lógico del
     experimento antecedente y el del alumno es `visitas` (confirmado por el profesor, EV-01). Lo que se
     mide es el trabajo del motor (desanidar, filtrar, calcular, agrupar, ordenar), equivalente consulta
     por consulta; la única diferencia, la geolocalización, está declarada como DV-01 (ADR-001).
  2. *¿Cómo garantizas que ninguna cifra viene de Docker o de un emulador?* Lo medido fuera de la Pi va a
     `results/entorno_prueba/`, que el reporte nunca lee, y el runner rechaza corridas cuyo `hostname` no
     sea la Raspberry (ADR-003, D-27).
  3. *¿Por qué no hay simulador si estaba en el plan?* Con la tarjeta disponible, el simulador respondía
     peor y más tarde lo que la Pi responde con certeza; QEMU no reproduce memoria, microSD ni
     temperatura (ADR-004, alternativas b y c descartadas).

## 2026-11-21 — Paso 1.0 (material): inventario de la Raspberry A
- **Resultado:** `hardware/inventario.md` con 8 piezas (HW-01 a HW-08): Pi Zero 2 WH, disipador
  (carcasa metálica con tornillos, almohadilla térmica y placa de cobre), microSD ADATA de 32 GB A1, cable
  USB-A a micro-USB genérico, cable con interruptor, lector de tarjetas USB-C, adaptadores mini-HDMI y
  OTG, y el multímetro del alumno. Cada dato marca su origen (foto, empaque, fabricante o alumno).
- **Hallazgos:** no hay **fuente de alimentación** (solo el cable) ni **medidor USB de energía** (S5).
  Las 7 fotos originales del celular traían la **ubicación GPS** en su EXIF, y la del empaque incluía el
  ticket de pago. `sips` conserva el EXIF, así que se escribió `hardware/limpiar_foto.swift` (ImageIO):
  las 8 fotos publicadas no tienen campos de ubicación, fecha ni dispositivo (verificado una por una) y
  el empaque se recortó sin el ticket.
- **Decisión menor (asistente, declarada):** D-29, A-04 se amplía a la alimentación por la intención del
  alumno de alimentar y conectar la Pi desde la Mac con un solo cable.
- **Pendiente del alumno:** conseguir un medidor USB o excluir M5; probar si el cable lleva datos.
- **Evidencia:** `hardware/inventario.md`, `hardware/fotos/`, EV-02; S4, S5 y S6 actualizados.

## 2026-11-21 — Material: cable con datos, Mac y exclusión de M5
- **Resultado:** el cable HW-04 **lleva datos** (la Mac reconoció un celular conectado con él). La
  computadora externa es una MacBook Pro M4 con 24 GB (HW-09). El lector HW-06 es un adaptador USB-C con
  USB-A, microSD y SD; con su puerto USB-A se conecta el cable a la Mac. Cadena prevista para A-04: Mac →
  adaptador → cable → micro-USB «USB» de la Pi.
- **Aclaración al alumno:** la Pi no tiene puerto USB estándar, sino dos micro-USB: «USB» (datos y
  alimentación) y «PWR IN» (solo alimentación). El asistente había escrito «puerto USB» refiriéndose a
  la etiqueta; el inventario ahora lo dice explícito.
- **Decisión (alumno):** D-30, excluir M5 porque no puede conseguir un medidor USB (S5 `refutado`). Se
  declara como **DV-02**, reversible si consigue uno antes de la etapa 6; las columnas `power_w_mean`,
  `energy_wh` y `energy_j_per_1000_docs` quedan vacías.
- **Evidencia:** `hardware/inventario.md` (HW-04, HW-06, HW-09), `protocol/desviaciones.md` (DV-02).

## 2026-11-21 — Análisis y plan de la etapa 1 (sistema operativo)
- **Resultado:** `context/etapas/etapa-1.md` con objetivo, candidatos investigados (versiones vigentes y
  fuentes), descartes con argumento, protocolo de medición en reposo, riesgos, plan por ramas y criterios
  de cierre.
- **Hallazgos de la investigación:** (1) la justificación de Ubuntu en T-13 («binarios de MongoDB para
  Ubuntu») solo valía para 18.04 y 20.04, sin soporte estándar; Ubuntu 26.04 se queda como alternativa
  oficial con otra pila. (2) MongoDB 4.4 depende de `libssl1.1`, ausente en los tres candidatos (OpenSSL 3):
  no los distingue, pero eleva el riesgo de S1 para la etapa 3.
- **Decisiones (alumno):** D-31 Wi-Fi por hotspot del celular (2.4 GHz) durante las mediciones, con
  alimentación desde la Mac; D-32 tres arranques de 10 min por candidato; D-33 candidatos Raspberry Pi OS
  Lite 64, DietPi 64 y Ubuntu Server 26.04 LTS.
- **Alternativas descartadas:** Ethernet por USB durante la etapa 1 (cada SO se configura distinto); un
  solo arranque por candidato; Debian oficial, Arch Linux ARM, Armbian, 64/32 bits mixto y Ubuntu 20.04.
- **Mensaje al profesor:** el alumno enviará la consulta sobre M5 (excluir, préstamo o compra de medidor).
- **Evidencia:** `context/etapas/etapa-1.md`, `context/decisiones.md` (D-31 a D-33).

## 2026-11-21 — Paso 1.1: investigación documental del sistema operativo
- **Resultado:** `protocol/sistema-operativo.md` §1–§5: criterios de descarte, ocho opciones descartadas
  con argumento y fuente, tabla de los tres candidatos (imagen, base, kernel, PostgreSQL, glibc,
  OpenSSL, `vcgencmd`, configuración sin pantalla, Ethernet por USB, cómo fijar la versión, memoria
  reportada por terceros), la nota de MongoDB y la lista de lo que se verifica en la Pi en 1.3.
- **Hallazgos:** PostgreSQL disponible: 17 en Raspberry Pi OS y DietPi (Debian 13) y 18 en Ubuntu 26.04;
  Raspberry Pi OS trae `rpi-usb-gadget` para Ethernet por USB (útil para A-04); **DietPi se actualiza a sí
  misma en el primer arranque**, lo que complica fijar su versión; en Ubuntu el Ethernet por USB es
  manual. Cada dato marca si viene de documentación oficial, de una fuente secundaria o si se verifica en
  la Pi.
- **Evidencia:** `protocol/sistema-operativo.md`.

## 2026-11-21 — Paso 1.2: protocolo y script de medición en reposo
- **Resultado:** `protocol/sistema-operativo.md` §6 (condiciones fijas, procedimiento por candidato,
  archivos que produce cada arranque, cómo se comparará, costo propio) y `provision/medir_reposo.sh`: corre
  en la Pi, espera a que systemd termine el arranque más 60 s, toma una muestra cada 5 s durante 10 min y
  guarda todo en RAM (`/dev/shm`) sin usar la red ni la microSD. Lee `/proc` y `/sys` con funciones de
  bash; solo crea `vcgencmd` y `sleep` por muestra.
- **Revisión:** shellcheck sin avisos. Al revisar se detectó que con `set -e` un comando informativo
  ausente en algún SO detendría toda la medición; se hicieron tolerantes. No se pudo probar en contenedor
  (Docker no estaba corriendo); el protocolo incluye una corrida de prueba de 20 s en la Pi.
- **Decisiones:** D-34 alimentación por «PWR IN» en la etapa 1 (propuesta del asistente aprobada por el
  alumno); D-35 temperatura ambiente no medida por falta de instrumento, con los tres candidatos en la
  misma franja horaria. Queda pendiente analizar la temperatura ambiente para M4 en la etapa 2.
- **Evidencia:** `protocol/sistema-operativo.md` §6, `provision/medir_reposo.sh`.

## 2026-11-26 — Transición de Claude Code a Codex (T-01)
- **Resultado:** `AGENTS.md` (Codex lee ese archivo, no `CLAUDE.md`): remite a `CLAUDE.md`, resume las
  reglas indispensables y explica cómo seguir desde Codex `/retomar`, `/cerrar`, las skills `registro-ia` y
  `factibilidad-motor` y el agente `auditor-reporte`. Se pasaron a `CLAUDE.md` dos datos que solo estaban
  en la memoria privada de Claude Code: el formato de las preguntas «Para defender» (con IDs citados,
  mostradas antes de anotarlas) y el contexto del material, el dataset y un posible artículo.
- **Decisión:** D-36 cambio de agente por falta de límite semanal (decisión del alumno). La primera sesión
  con Codex registra su modelo exacto en `ia/modelos.md`.
- **Evidencia:** `AGENTS.md`, `CLAUDE.md` §Trabajo paso a paso y §Entorno, `ia/modelos.md`.

## 2026-11-26 — Conexión, alimentación y reloj de Raspberry A (T-08, paso 2.5)

- El alumno confirmó la alimentación desde la Mac por su adaptador USB-C y el cable
  micro-USB, con el cortacorriente HW-05 en línea antes del puerto USB de datos de la Pi.
  Se midieron RTT, jitter, pérdida,
  copia verificada y desfase de reloj por hotspot. La prueba de carga de CPU registró
  14 lecturas de flags 0x0.
- Se respaldó la configuración de arranque y se habilitó el controlador USB en modo
  periférico. La Pi creó usb0 con g_ether, pero el controlador quedó en estado
  `not attached` y la Mac no enumeró el dispositivo. A-04 sigue abierta.
- Los datos y el método se guardaron en `telemetry/conexion.md` y en la carpeta
  `results/raw/analisis/conexion/edge-a-20261126/`.

- Identificado el cortacorriente HW-05, queda pendiente probar la enumeración con el cable
  directo y repetir la comprobación de alimentación para ese montaje si se adopta.
- Tras el apagado, se quitó HW-05 y se usó el mismo cable directo. La Pi volvió al
  hotspot y la Mac enumeró la Pi como RNDIS/Ethernet Gadget. SSH por USB funcionó.
  Evidencia en `usb-sin-cortacorriente.txt`.
- Con el mismo montaje directo y en el mismo arranque, el RTT medio pasó de 15.239 ms
  por hotspot a 0.882 ms por USB. Se confirmaron las dos rutas SSH y ambos enlaces
  dieron 40 de 40 respuestas y copias con SHA-256 coincidente. Se registraron 14
  comprobaciones con flags 0x0 en la carga breve por USB. A-04 pendiente de auditoría.

- El alumno solicitó completar la Fase 0 sin hotspot. Se habilitó el servicio USB de
  arranque, se verificó el alias `edge-a-usb` tras el reinicio y se comprobó una sesión
  nueva por USB con `wlan0` abajo. D-43 cierra A-04 para este montaje.
