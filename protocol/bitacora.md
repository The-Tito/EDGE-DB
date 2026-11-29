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

## 2026-11-26 — Modelos de Codex y preparación de 1.3 (T-01, T-13)
- **Resultado:** PR #14 fusionado y `develop` local actualizado. Configuración de Sol medio como valor
  diario y perfiles de consulta Sol alto y Astra alto (D-37).
- **Decisión:** el alumno aprobó el horario y el orden de medición, así como el manejo de la
  autoactualización inicial de DietPi (D-38).
- **Evidencia:** `AGENTS.md`, `.codex/`, `protocol/sistema-operativo.md` §6.1–6.2, `ia/registro-prompts.md`.

## 2026-11-26 — Paso 1.3, primera corrida de Raspberry Pi OS Lite (T-13)

- **Procedimiento.** Segundo arranque físico tras la configuración inicial. Sesión SSH cerrada durante
  el muestreo. Se copiaron los archivos de RAM a la Mac antes de otro reinicio.
- **Resultado.** Primera muestra a las 01:31:15 y cierre a las 01:41:18, hora de Ciudad de México.
  Se verificaron 120 muestras, el archivo `listo`, el registro de errores vacío y `throttled=0x0`
  al inicio, durante el muestreo y al terminar.
- **Evidencia.** `results/raw/analisis/so/rpios/rpios-arranque1/` y `results/raw/analisis/so/rpios/imagen.txt`.

## 2026-11-26 — Interrupción antes de iniciar la segunda corrida de Raspberry Pi OS Lite (T-13)

- **Procedimiento.** Se comprobó que la corrida 1 estaba copiada en la Mac y se solicitó el reinicio.
  Un nuevo identificador de arranque confirmó el tercer arranque físico.
- **Incidencia.** SSH respondió brevemente. SCP se cerró antes de transferir el script y después se
  perdió la resolución de `edge-a.local`. La IP anterior tampoco respondió por SSH. La Mac conservó
  su conexión al hotspot.
- **Resultado.** Ningún intento inició el muestreador de la corrida 2. Queda pendiente restablecer el
  acceso a la Pi y verificar el arranque antes de lanzar la corrida.

## 2026-11-26 — Paso 1.3, segunda corrida de Raspberry Pi OS Lite (T-13)

- **Recuperación.** El alumno confirmó dos dispositivos en el hotspot. Se verificó el acceso a la Pi,
  un nuevo arranque a las 01:59:03, el reloj sincronizado y `throttled=0x0`. Ese arranque sustituyó
  al que perdió la conexión antes de medir.
- **Resultado.** Primera muestra a las 02:02:53 y cierre a las 02:12:56, hora de Ciudad de México.
  Se verificaron 120 muestras, el archivo `listo`, el registro de errores vacío y `throttled=0x0`
  al inicio, durante el muestreo y al terminar. La copia a la Mac terminó antes de otro reinicio.
- **Evidencia.** `results/raw/analisis/so/rpios/rpios-arranque2/`.

## 2026-11-26 — Paso 1.3, tercera corrida y PostgreSQL en Raspberry Pi OS Lite (T-13)

- **Procedimiento.** Se verificó un nuevo arranque y se inició la corrida por la IP de la Pi. SSH
  quedó cerrado durante el muestreo. Al recoger los datos, la Mac estaba en otra red. El alumno
  la reconectó al hotspot y se copiaron los archivos de RAM antes de otro reinicio.
- **Resultado.** Primera muestra a las 02:19:49 y cierre a las 02:29:52, hora de Ciudad de México.
  Se verificaron 120 muestras, `listo`, el registro de errores vacío y `throttled=0x0` al inicio,
  durante el muestreo y al terminar. Los tres arranques de Raspberry Pi OS Lite quedaron copiados.
- **PostgreSQL.** Después de copiar la tercera corrida se ejecutó `apt-get update` y
  `apt-cache policy postgresql`. El metapaquete candidato es `17+278+deb13u1` y no estaba instalado.
- **Evidencia.** `results/raw/analisis/so/rpios/rpios-arranque3/` y
  `results/raw/analisis/so/rpios/postgresql.txt`.

## 2026-11-26 — Preparación de DietPi para el paso 1.3 (T-13)

- **Procedimiento.** Se grabó y verificó la imagen local de DietPi. Se usaron el hotspot y la llave
  SSH del experimento. El hotspot asignó una dirección distinta a la de Raspberry Pi OS Lite.
- **Resultado.** DietPi actualizó de 10.8.2 a 10.9.3 y reinició con el núcleo `6.18.60+rpt-rpi-v8`.
  El alumno completó la instalación mínima y conservó la consola UART. La encuesta opcional quedó
  desactivada. Se verificaron la etapa de instalación 2, la sesión por llave como `edge`, `sudo` y
  `throttled=0x0`.
- **Observación.** `timedatectl` no pudo conectarse al bus del sistema en la instalación base.
  Se comprobó la zona horaria mediante `/etc/localtime`. DietPi usa Dropbear y se comprobó que
  `tar` está disponible para transferir los archivos por SSH.
- **Evidencia.** `results/raw/analisis/so/dietpi/imagen.txt`.

## 2026-11-26 — Paso 1.3, tres corridas y PostgreSQL en DietPi (T-13)

- **Procedimiento.** Las tres corridas de DietPi 10.9.3 se ejecutaron consecutivamente. Se cerró
  SSH durante cada muestreo y se verificó la copia en la Mac antes del siguiente reinicio. El
  aviso sonoro se activó al cerrarse SSH durante los reinicios programados y la conexión volvió
  automáticamente en los tres casos.
- **Resultado.** Cada corrida produjo 120 muestras, el archivo `listo` y `throttled=0x0` al inicio,
  durante el muestreo y al terminar. Los intervalos en hora de Ciudad de México fueron
  03:23:28–03:33:31, 03:36:46–03:46:48 y 03:50:04–04:00:07. Cada registro contiene el aviso
  esperado de `timedatectl` al intentar acceder al bus del sistema.
- **PostgreSQL.** Tras completar las tres corridas, `apt-get update` y
  `apt-cache policy postgresql` confirmaron el metapaquete candidato `17+278+deb13u1` sin instalarlo.
- **Evidencia.** `results/raw/analisis/so/dietpi/`.

## 2026-11-26 — Primer arranque de Ubuntu Server para el paso 1.3 (T-13)

- **Procedimiento.** El alumno confirmó que la Pi estaba conectada al hotspot. Se verificó el
  acceso por SSH con la llave del experimento como `edge` y el uso de `sudo` sin contraseña.
- **Resultado.** Ubuntu Server 26.04.1 LTS (`aarch64`), hostname `edge-a`, zona horaria
  `America/Mexico_City` y reloj sincronizado por NTP. `cloud-init` reportó `done` sin errores,
  systemd reportó `running` sin unidades fallidas y `vcgencmd get_throttled` devolvió `throttled=0x0`.
  Quedan pendientes los tres arranques medidos y la consulta de PostgreSQL.
- **Evidencia.** Verificación por SSH y `results/raw/analisis/so/ubuntu/imagen.txt`.

## 2026-11-26 — Interrupción antes de la primera corrida de Ubuntu (T-13)

- **Procedimiento.** Antes de reiniciar para medir, se detectó `apt-daily-upgrade.service` en curso
  y se esperó a que terminara. La unidad empezó a las 06:15:48, hora de Ciudad de México, tras
  completarse `apt-daily.service`. La última consulta por SSH aún la mostró en ejecución.
- **Incidencia.** Desde las 06:22 la Pi siguió respondiendo a `ping` y aceptando conexiones TCP en
  el puerto 22, pero el servidor SSH dejó de enviar el saludo inicial. La causa queda por confirmar.
- **Resultado.** No se solicitó un reinicio ni se inició el muestreador.
- **Seguimiento.** SSH seguía sin responder a las 06:32. La Mac entró en reposo y al despertar
  se conectó a otra red. Se intentó volver al hotspot, que no estaba disponible desde la Mac.
  Quedó pendiente restablecer la conexión de la Mac para comprobar el estado de la Pi.
- **Verificación a las 08:05.** El alumno reconectó la Mac al hotspot. La dirección anterior de la
  Pi quedó sin resolver por ARP y ninguna otra dirección de cliente respondió por SSH. Quedó
  pendiente revisar la consola mini-HDMI para comprobar el estado de Ubuntu.
- **Consola a las 08:07.** El alumno conectó un monitor por mini-HDMI y no observó respuesta. La
  Pi seguía fuera del hotspot. Se propuso solicitar un reinicio desde un teclado por OTG.
- **Recuperación parcial a las 08:11.** Tras la reconexión de la alimentación, la Pi apareció en
  su dirección anterior y respondió a `ping`. El puerto 22 aceptó TCP, pero la conexión SSH volvió
  a agotar el tiempo de espera antes del saludo. No se pudo verificar el identificador del arranque.
- **Verificación a las 08:14.** El monitor seguía sin detectar señal. La Pi respondió a `ping`,
  pero SSH agotó nuevamente el tiempo de espera antes del saludo. Quedó pendiente inspeccionar
  la microSD desde la Mac.

## 2026-11-26 — Lectura de la microSD de Ubuntu tras la pérdida de SSH (T-13)

- **Procedimiento.** El alumno puso la microSD en la Mac. Se leyó la partición Linux con `debugfs`
  en modo de solo lectura y se recuperaron 2,618 entradas del journal de dos arranques.
- **Primer arranque.** `apt-daily.service` tardó 20 min 8 s y registró un pico de 183.8 MiB.
  `apt-daily-upgrade.service` empezó a las 06:15:48. La última sesión SSH cerró a las 06:22:25
  y la última entrada recuperada del journal quedó a las 06:22:35.
- **Segundo arranque.** El journal confirma un identificador nuevo y el inicio de SSH. Después
  de sincronizarse el reloj, `apt-daily.service` empezó a las 08:11:20 y `fwupd.service` a las
  08:11:24. La última entrada quedó a las 08:11:30. El puerto 22 siguió aceptando TCP sin
  completar el saludo SSH.
- **Interpretación.** La actividad automática de APT coincide con ambos episodios. El journal
  recuperado no contiene mensajes de procesos eliminados por falta de memoria y no confirma
  qué causó la pérdida de SSH. Ubuntu sigue con cero corridas.
- **Evidencia.** `results/raw/analisis/so/ubuntu/diagnostico-arranque.txt`.

## 2026-11-26 — Preparación del arranque de diagnóstico de Ubuntu (T-13)

- **Decisión.** El alumno autorizó un arranque de diagnóstico con los temporizadores de APT
  pausados para comprobar la estabilidad de SSH. Es una prueba fuera de la serie de mediciones.
- **Procedimiento.** Se respaldó el `cmdline.txt` original en
  `../imagenes-so/ubuntu-26.04.1-cmdline-original.txt`, fuera del repositorio. A la línea activa
  de arranque se añadieron `systemd.mask=apt-daily.timer` y
  `systemd.mask=apt-daily-upgrade.timer`. Se verificó la copia y se expulsó la microSD.
- **Resultado.** En el nuevo arranque, ambos temporizadores aparecieron como `masked-runtime` y sus
  servicios quedaron inactivos. SSH respondió a los controles de los 96, 161 y 227 s del mismo
  arranque. El alumno pidió abreviar el diagnóstico e iniciar las mediciones.
- **Restauración.** A las 08:30:44 se verificó que el SHA-256 de la línea de arranque restaurada
  coincidía con el del respaldo original. Se solicitó un reinicio limpio para volver a la
  configuración normal antes de medir.

## 2026-11-26 — Ajuste de APT para medir Ubuntu (T-13, D-39)

- **Arranque con configuración original.** SSH volvió y los temporizadores de APT se activaron.
  `apt-daily.service` terminó a las 08:32:16, tras 8.5 s y un pico de 94.9 MiB. A continuación
  se inició `apt-daily-upgrade.service`, que seguía en ejecución al preparar la medición.
- **Decisión.** El alumno aprobó pausar los dos temporizadores en las tres corridas de Ubuntu y
  declarar el ajuste en A-02. Se verificó y sincronizó la línea de arranque modificada a las 08:34:42.
- **Incidencia.** Se solicitó un reinicio limpio. La Pi siguió respondiendo a `ping`, con conexiones
  SSH reiniciadas por el servidor antes del intercambio. El muestreador aún no se lanzó.
- **Recuperación.** Tras el ciclo de alimentación hecho por el alumno, se verificó el nuevo
  identificador de arranque, el reloj sincronizado y los dos temporizadores como `masked-runtime`.
  El muestreador de la primera corrida se lanzó a las 08:42:40, hora de Ciudad de México.

## 2026-11-26 — Primera corrida de Ubuntu con APT pausado (T-13, D-39)

- **Resultado.** Muestreo de 08:43:52 a 08:53:56, hora de Ciudad de México. Se verificaron
  120 muestras, el archivo `listo`, el registro de errores vacío y `throttled=0x0` en todas las
  comprobaciones. Coincidieron los SHA-256 de los diez archivos en la Pi y en la Mac.
- **Evidencia.** `results/raw/analisis/so/ubuntu/ubuntu-arranque1/`.

## 2026-11-26 — Segunda corrida de Ubuntu con APT pausado (T-13, D-39)

- **Resultado.** Muestreo de 08:57:14 a 09:07:18, hora de Ciudad de México. Se verificaron
  120 muestras, el archivo `listo`, el registro de errores vacío y `throttled=0x0` en todas las
  comprobaciones. Coincidieron los SHA-256 de los diez archivos en la Pi y en la Mac.
- **Evidencia.** `results/raw/analisis/so/ubuntu/ubuntu-arranque2/`.

## 2026-11-26 — Tercera corrida de Ubuntu con APT pausado (T-13, D-39)

- **Resultado.** Muestreo de 09:10:48 a 09:20:48, hora de Ciudad de México. La corrida terminó con
  119 muestras completas; los intervalos observados fueron de 5.033 a 5.037 s. El bucle corta
  según el tiempo transcurrido y la duración de la iteración incluye la lectura de las métricas.
  Se verificaron `listo`, el registro de errores vacío y `throttled=0x0` en todas las comprobaciones.
  Coincidieron los SHA-256 de los diez archivos en la Pi y en la Mac.
- **Horario.** Ubuntu se midió más tarde que Raspberry Pi OS Lite y DietPi el mismo día, después de
  las incidencias de arranque. Considerar la diferencia de horario al comparar temperatura.
- **Evidencia.** `results/raw/analisis/so/ubuntu/ubuntu-arranque3/`.

## 2026-11-26 — Consulta de PostgreSQL y restauración del arranque de Ubuntu (T-13, D-39)

- **PostgreSQL.** Después de verificar la tercera copia, `apt-get update` y `apt-cache policy
  postgresql` confirmaron el metapaquete candidato `18+290ubuntu1` para arm64, sin instalarlo.
- **Restauración.** A las 09:23:51 se verificó que el SHA-256 de la línea de arranque coincidía
  con el del respaldo original. La configuración original se aplicará en el siguiente arranque.
- **Evidencia.** `results/raw/analisis/so/ubuntu/postgresql.txt`. Los nueve arranques medidos de
  los tres candidatos quedaron en la Mac para revisión del alumno.

## 2026-11-26 — Comparación de sistemas en reposo (T-13, paso 1.4)

- **Resultado.** Las medianas de memoria disponible por arranque fueron de 403.7–404.0 MiB en
  DietPi, 274.0–276.9 MiB en Raspberry Pi OS Lite y 225.1–226.5 MiB en Ubuntu con D-39.
- **Recomendación.** DietPi 10.9.3 arm64 por el margen de RAM. La elección A-02 corresponde al alumno.
- **Evidencia.** Tabla por arranque y método en `protocol/sistema-operativo.md` §7.

## 2026-11-26 — Elección del sistema operativo (T-13, paso 1.4)

El alumno eligió DietPi 10.9.3 arm64 por el margen de memoria medido y aceptó comprobar el enlace USB en A-04. D-40 cierra A-02. Evidencia en ADR-005 y en la comparación de las nueve corridas de §7 del protocolo de sistema operativo.

## 2026-11-26 — Análisis de ajustes para DietPi (T-13, paso 1.5)

Se documentaron seis ajustes y sus efectos posibles en los dos motores. La primera variante propuesta es zram. La imagen local de DietPi conserva el SHA-256 registrado en la medición. A-03 sigue abierta para la prueba antes/después.

## 2026-11-26 — Reinstalación de DietPi (T-13)

Tras reinstalar la microSD y volver a encender la Pi, se verificó por SSH que edge-a arrancó con DietPi 10.8.2 arm64. El archivo /boot/dietpi/.install_stage indicaba 0. Queda pendiente completar la configuración inicial y comprobar la versión frente a 10.9.3, usada en las mediciones. La verificación fue de lectura. La comparación de swap y zram sigue pendiente.

## 2026-11-26 — Acceso a DietPi pendiente (T-13, paso 1.6)

Al retomar la configuración inicial, SSH agotó el tiempo de espera en el último destino conocido. La ruta desde la Mac usaba una subred distinta de la del hotspot del último arranque. Queda pendiente recuperar el acceso, comprobar el estado del asistente y contrastar la versión instalada con la de referencia. La Pi no recibió comandos y no se iniciaron mediciones.

Con la Mac ya en la subred del hotspot y la Pi encendida según el alumno, la última IP volvió a agotar el tiempo de espera por SSH. La primera comprobación de vecinos tampoco detectó la Pi en la subred.

## 2026-11-26 — Recuperación del primer arranque de DietPi (T-13, paso 1.6)

- **Diagnóstico.** Tras recuperar el enlace Wi-Fi, SSH confirmó DietPi 10.8.2 arm64 y etapa 0. La partición raíz ocupaba 29 GiB, pero su ext4 seguía en 933 MiB y carecía de journal. El asistente de DietPi exige ese journal para continuar.
- **Recuperación.** Se reactivó `dietpi-fs_partition_resize.service` con el marcador `dietpi_skip_partition_resize`, de modo que el servicio completara ext4 dentro de la partición existente. Después del siguiente reinicio se verificaron la raíz de 29 GiB, el montaje de ext4 con journal y el acceso por SSH. Evidencia: `/var/lib/dietpi/logs/fs_partition_resize.log`, `df -h /` y el registro del kernel.
- **Actualización inicial.** El actualizador de DietPi confirmó que ofrecía 10.9.3 y se ejecutó como servicio transitorio para continuar si se interrumpía SSH. Después del reinicio se comprobó DietPi 10.9.3, núcleo `6.18.60+rpt-rpi-v8`, etapa 1 y `throttled=0x0`. La versión y el núcleo coinciden con la referencia del paso 1.3.
- **Asistente inicial.** El alumno introdujo las contraseñas en la terminal. Se completó la instalación mínima, se conservó la consola UART y se dejó desactivada la encuesta. Después de otro reinicio se verificaron etapa 2, acceso como `edge` con la llave del experimento, `sudo -n` y zona `America/Mexico_City`.
- **Comparación de ajustes.** Frente a `results/raw/analisis/so/dietpi/dietpi-arranque1/estatico.txt`, coinciden DietPi, núcleo, glibc, OpenSSL, los seis servicios en ejecución, los cuatro temporizadores activos y la GPU con 16 MiB. En el sistema reinstalado se verificaron el ahorro de energía del Wi-Fi desactivado, `journald` en `/run/log/journal`, `/var/log` en `tmpfs` y los temporizadores de APT enmascarados. El script `apt-compat` de cron termina de inmediato bajo systemd.
- **Diferencia pendiente.** `AUTO_SETUP_SWAPFILE_SIZE=0` y `/proc/swaps` contiene solo el encabezado. La referencia tenía `/var/swap` con 1 624 060 KiB. La comparación de A-03 queda pendiente de la auditoría del alumno y de recuperar y verificar la condición de referencia. Aún no se ejecutó el muestreador.

## 2026-11-26 — Línea base de DietPi sin intercambio (T-13, A-03, D-41)

- El alumno aceptó mantener desactivado el intercambio para esta línea base. Se reinició la Pi, se verificaron la etapa 2, la ausencia de swap y zram, y se lanzó `provision/medir_reposo.sh` con 60 s de estabilización, 600 s de muestreo e intervalo nominal de 5 s. SSH quedó cerrado durante la captura.
- Se recogieron 120 muestras entre las 21:22:41 y las 21:32:44, hora de Ciudad de México, con intervalos de 5.022 a 5.023 s. La mediana de memoria disponible fue 405.0 MiB (396.5–405.5 MiB), la CPU ocupada fue 0.12 % y la temperatura media del SoC fue 37.3 °C. Swap total y libre se mantuvieron en cero y `throttled` fue `0x0` antes, durante y después. La temperatura ambiente quedó sin medir (D-35).
- Se verificaron `listo` y la coincidencia del SHA-256 de `muestras.csv` entre la Pi y la Mac. El único aviso fue el fallo conocido de `timedatectl` al acceder al bus del sistema. El marcador de sincronización de `systemd-timesyncd` precede a la primera muestra. Evidencia en `results/raw/analisis/so/ajustes/dietpi-sin-swap/dietpi-arranque1/`.
- El alumno indicó «continuamos» tras recibir el resultado y se tomó como visto bueno para avanzar. Se añadió a S2 la evidencia parcial del arranque. La política de intercambio para la matriz se decidirá con evidencia bajo carga.

## 2026-11-26 — Preparación de la etapa 2 (T-03, T-08)

Se preparó `context/etapas/etapa-2.md` para revisión. Reutiliza el inventario físico y el acceso Wi-Fi, fija cómo comprobar el inventario automático y propone la comparación de telemetría, enlace y alimentación. El paso 2.1 empezará después de la aprobación del plan (D-18).

El alumno aprobó el plan con «aprobamos». Se abrió `feature/T-03-inventario-fisico` para el paso 2.1, con sus resultados e inventario en la copia `EDGE-DB-inventario-fisico`.

## 2026-11-26 — Inventario físico y prueba de microSD (T-03, paso 2.1)

- El alumno aprobó el plan de la etapa 2. Se reutilizaron las fotos y el inventario de materiales.
  La Mac se identificó como `Mac16,8`, M4 Pro, 24 GB y macOS 27.2.1 (`26B131`).
- Linux detectó 31 268 536 320 bytes en `mmcblk0`. Con `fio` 3.39 se midieron lectura y escritura
  secuencial y aleatoria sobre un archivo de 64 MiB en la microSD. El ejecutable se extrajo en RAM
  junto con sus bibliotecas y se retiró al terminar, junto con el archivo temporal.
- Los cuatro trabajos completaron sus operaciones sin errores. `get_throttled=0x0` antes y después.
  La capacidad completa queda sin verificar. La prueba de alimentación corresponde a A-04.
- Parámetros en `hardware/microsd.fio` y datos crudos en `results/raw/analisis/microsd/edge-a-20261126/`.
  El alumno indicó «continuamos» tras recibir el resultado y se tomó como visto bueno para pasar a 2.2.

## 2026-11-26 — Acceso SSH por alias (T-03, paso 2.2)

- Se añadió `Host edge-a` al `~/.ssh/config` de la Mac. Se usaron la cuenta `edge`, la llave dedicada
  y la clave de host ya verificada en la reinstalación. `HostName` apunta a la IP del hotspot y
  `HostKeyAlias` permite conservar esa identidad si cambia la dirección.
- Desde la Mac, `ssh edge-a hostname` devolvió `edge-a` sin pedir contraseña. Se comprobó en modo
  no interactivo que la cuenta remota es `edge` y que `sudo -n id -u` devuelve `0`.
- El procedimiento de recuperación quedó en `hardware/README.md` §Acceso a Raspberry A.
- El alumno confirmó «revisado, continua» y se abrió la rama del inventario automático (2.3).

## 2026-11-26 — Inventario automático de Raspberry A (T-03, paso 2.3)

- Aprobado el acceso por `ssh edge-a`, se creó `hardware/inventario.sh` para consultar la Pi con
  Bash, Perl base y las utilidades disponibles en DietPi. Los formatos se generaron en la Pi por SSH
  y se guardaron en la Mac como `hardware/edge-a.json` y `hardware/edge-a.txt`.
- Se comprobó la presencia de los identificadores de la placa y microSD, los campos de RAM e
  intercambio, firmware, temperatura del SoC, frecuencia, tensión del núcleo, flags e IP/RSSI.
  La captura JSON registró DietPi 10.9.3, cuatro Cortex-A53, 16 MiB de GPU y swap total de cero.
- Pasaron `bash -n`, ShellCheck y la validación del JSON y los campos de ambas salidas. Se actualizó
  S3 con la identificación de Raspberry A. El alumno confirmó la revisión del inventario con «revisado, continua».

## 2026-11-26 — Costo de telemetría de Raspberry A (T-08, paso 2.4)

- El alumno revisó el inventario del paso 2.3. Se ejecutó la comparación en la Pi con datos
  temporales en RAM. Para transferir los archivos se usó SSH porque Dropbear carece del servidor SFTP.
- En 31 muestras se verificaron CPU, memoria disponible, sectores de microSD, temperatura, frecuencia,
  flags y contador OOM. La mediana del intervalo fue 1.00 s. El costo estimado en reposo fue de
  0.67 puntos de CPU global y 5504 KiB de RSS del proceso principal. RSS del motor pendiente.
- Se verificaron en la Mac los cuatro hashes SHA-256. Método, límites y evidencia en
  `telemetry/overhead.md`. El alumno revisó el paso y pidió pasar al 2.5. Se registró D-42, que cierra A-05.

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

## 2026-11-26 — Fase 0 de Raspberry A por Ethernet USB (T-08, paso 2.6)

- A petición del alumno, se realizó la captura con Ethernet USB directo y sin usar
  el hotspot. Se verificó `wlan0` abajo al inicio y al final. Se registraron el montaje,
  la versión del sistema, el almacenamiento, el intercambio y el desfase de reloj.
- Los SHA-256 del script y de las muestras coincidieron entre Pi y Mac. La línea base
  tiene 602 muestras y 601.01 s entre extremos. No se observaron flags de throttling
  ni incrementos de OOM. No se midió temperatura ambiente por falta de instrumento.
- Evidencia en `telemetry/fase0.md` y `results/raw/fase0/edge-a-usb-20261126/`.
  El alumno confirmó la revisión del paso con «revisado».

## 2026-11-27 — Integración de la etapa 2 y cierre de sesión

- El alumno fusionó los PR #15 a #21. El inventario, el muestreador, la conexión USB
  y la Fase 0 quedaron en `develop` (`3165558`). Se verificó que no había PR abiertos.
- T-08 queda en curso. Se verificó la telemetría de reposo en Raspberry A y queda
  pendiente comprobar el RSS del motor y el costo del muestreo bajo carga.
- El cierre de sesión conserva para revisión los criterios de la etapa 2 y las
  limitaciones de Raspberry B, temperatura ambiente y capacidad total de la microSD.

## 2026-11-27 — Cierre formal de la etapa 2 (T-03, T-08)

- **Confirmación del alumno:** «confirmo, seguimos», después de revisar los criterios de cierre
  y el alcance de Fase 0 en Raspberry A.
- **Resultado:** se cierran la etapa 2 y T-03 en el grafo. El inventario físico y automático,
  la prueba de E/S de la microSD y el acceso desde la Mac quedan documentados en `hardware/`.
  La verificación de escritura de toda la tarjeta queda pendiente de un respaldo.
- **Evidencia:** coincidió el hash del CSV y el resumen regenerado fue idéntico a
  `results/raw/fase0/edge-a-usb-20261126/resumen.json`. A-04 y A-05 ya se cerraron con D-43 y D-42.
- **Alcance:** Fase 0 caracteriza el reposo de Raspberry A con carcasa disipadora y Ethernet USB.
  Raspberry B y temperatura ambiente quedan pendientes para las comparaciones térmicas (S3, S4, S6, A-12).
  T-08 sigue en curso hasta verificar RSS del motor y costo del muestreador bajo carga en el piloto (D-42).
- **Para defender**
  1. *¿Por qué se eligió Ethernet USB?* En el mismo arranque, el RTT medio fue 0,882 ms por USB y
     15,239 ms por hotspot. Ambos enlaces conservaron el SHA-256 de la copia de 4 MiB y se verificó la
     reconexión USB tras reiniciar y el acceso por USB con `wlan0` abajo (A-04, D-43, `telemetry/conexion.md`).
  2. *¿Cuánto costó medir a 1 Hz?* En la prueba corta de reposo, el muestreador añadió unos 0,67 puntos
     porcentuales de CPU y su proceso principal ocupó 5,38 MiB de RSS (A-05, D-42, `telemetry/overhead.md`).
  3. *¿Qué se puede concluir sobre la temperatura?* El SoC de A estuvo entre 36,48 y 40,24 °C en reposo.
     Para estimar el efecto del disipador faltan las pruebas cruzadas y la temperatura ambiente
     (`telemetry/fase0.md`, S3, S4, A-12).

## 2026-11-27 — Propuesta para la etapa 3 (T-04, T-14)

- `context/etapas/etapa-3.md` propone investigar candidatos de MongoDB, probar los motores
  uno a la vez en Raspberry A y registrar los resultados de factibilidad con sus limitaciones.
- El plan distingue la prueba de humo de la medición con Q1 y Q2 sobre el dataset de la etapa 4.
  La aprobación del plan y las decisiones A-06 a A-08 siguen pendientes (D-18).

## 2026-11-27 — Aprobación de la etapa 3 e investigación de MongoDB (T-14, paso 3.1)

- El alumno aprobó el plan con «apruebo». La etapa 3 y T-14 pasan a estar en curso en el grafo.
- `protocol/mongodb-opciones.md` contrasta la ISA, las dependencias, el soporte y las operaciones
  de Q1/Q2. Se documentó el requisito de ARMv8.2-A desde 4.4.19 y se inspeccionaron las
  dependencias ELF del oficial 4.4.18 y del comunitario 7.0.40. Ambos requieren OpenSSL 1.1 y sus
  hashes coincidieron con los publicados. La descarga del tarball 9.0.8 excedió el tiempo de espera.
- Se propone usar 9.0.8 oficial como control y después ensayar 7.0.40 comunitario con bibliotecas
  de compatibilidad limitadas al proceso de prueba. La auditoría del alumno y la prueba en
  Raspberry A quedan pendientes. A-06 sigue abierta.

## 2026-11-27 — Auditoría documental del paso 3.1 (T-14)

Se repitieron SHA-256 e inspección ELF de 4.4.18 y 7.0.40. Se mantuvo la recomendación de 7.0.40
por la evidencia en Cortex-A53 y se precisó cuándo un fallo de dependencias justifica cambiar
de candidato. La valoración y las fuentes están en `protocol/mongodb-opciones.md`. A-06 sigue abierta.

## 2026-11-27 — Ensayo de versiones de MongoDB en Raspberry A (T-14, paso 3.2)

El alumno pidió continuar. Tras reconectar la Pi se restableció SSH por Ethernet USB.
Dropbear carecía del servidor SFTP en la ruta esperada por SCP. Se transfirieron los
archivos por SSH y se corrigió el acceso a `vcgencmd` usando `sudo -n`.

El binario oficial 9.0.8 resolvió sus dependencias y terminó por SIGILL con código 132.
El comunitario 7.0.40 arrancó con OpenSSL 1.1 limitado al ensayo. Se verificó persistencia
tras reiniciar y se capturaron 121 muestras de reposo con RSS mediano de 145,25 MiB.
Tras la pérdida del enlace USB se recuperaron los archivos por el hotspot y se verificó
su SHA-256 y la limpieza. El desfase del reloj quedó registrado y la duración se calculó
por uptime. A-06 sigue abierta para revisión. [Registro de factibilidad](factibilidad.md)

## 2026-11-27 — Elección de MongoDB para el piloto (T-14, paso 3.3)

Tras la revisión del ensayo, el alumno pidió continuar. Se adoptó MongoDB 7.0.40
comunitario para el piloto (D-44, ADR-006). Queda pendiente medir Q1, Q2 y concurrencia.
El alumno indicó usar USB para el siguiente acceso. La interfaz Ethernet USB figuró
inactiva durante la comprobación desde la Mac.

## 2026-11-27 — Recuperación de SSH por Ethernet USB antes de Q1 y Q2

El alumno pidió recuperar el USB. La Mac mostraba `en10` inactiva aunque la Pi reportaba
`usb0` arriba y Dropbear activo. Desde el hotspot se descargó `g_ether` y se reinició
`edge-a-usb.service` para volver a cargarlo. Se validó el inicio de sesión por IPv6 local
y la transferencia de 64 MiB en ambos sentidos con coincidencia de SHA-256.
[Procedimiento de recuperación](../telemetry/conexion.md#recuperar-ethernet-usb-desde-el-hotspot)

## 2026-11-27 — Q1 y Q2 preliminares en MongoDB antes de PostgreSQL (T-14)

El alumno indicó iniciar por USB. Se probaron las operaciones de ADR-001 en 7.0.40
comunitario con seis documentos sintéticos y se verificó cada salida contra un resultado
esperado. Q1 y Q2 pasaron 72 comprobaciones cada una. Se registraron 15 muestras por
consulta con RSS mediano de 146,05 MiB para Q1 y 146,64 MiB para Q2, sin incremento
del contador OOM. Se verificó la limpieza del montaje. Quedan pendientes las consultas
sobre el dataset definitivo y su comparación entre motores. [Registro](factibilidad.md)

## 2026-11-27 — Opciones de PostgreSQL (A-08, paso 3.5)

Desde USB, APT en Raspberry A identificó `postgresql-17` en
`17.12-0+deb13u1`. La simulación propuso 25 paquetes nuevos y cero retiradas o
actualizaciones. Para el ensayo se recomienda la rama de Debian y un ajuste inicial
de memoria con 64 MB de búfer compartido, 2 MB por operación, ocho conexiones,
consultas sin trabajadores paralelos y JIT desactivado. A-08 sigue abierta para
la prueba de factibilidad y la auditoría del alumno. [Comparación](postgresql-opciones.md)

La segunda verificación por USB confirmó el mismo candidato y 405 MiB disponibles.
Se documentó cuándo tendría sentido comparar con 18 y qué medir con el dataset del piloto.

## 2026-11-27 — Instalación de PostgreSQL interrumpida (T-04, paso 3.6)

Tras recuperar SSH por Ethernet USB se comprobó que no había otro motor instalado.
Como la Pi carecía de ruta a Internet, la Mac descargó los 25 archivos seleccionados
por APT. Sus SHA-256 coincidieron con el índice de Debian y se verificaron de nuevo en
la Pi. El intento de instalación local con APT y `--no-download` no pudo obtener
archivos. Se usó `dpkg -i` con el lote verificado. La última salida recibida
corresponde al desempaquetado de `libllvm19`. Después expiró SSH y la Pi dejó de
responder por USB y por la dirección conocida del hotspot. El estado de los
paquetes y la causa de la interrupción quedan por verificar en la Pi.
[Evidencia de instalación](../results/raw/factibilidad/postgres/edge-a-20261127/)

## 2026-11-27 — PostgreSQL operativo tras recuperar USB (T-04, paso 3.6)

Se recuperó SSH por USB y se reanudó la instalación verificada en una unidad
transitoria de systemd. PostgreSQL 17.12 arrancó, conservó las seis visitas tras
reiniciarse y devolvió las salidas esperadas en 72 repeticiones de cada consulta.
Las capturas no registraron nuevos OOM ni bits de limitación del firmware.
A-08 sigue abierta para la auditoría del alumno.
[Mediciones y planes](factibilidad.md) · [ADR-007](decisiones/ADR-007-postgresql.md)

## 2026-11-27 — Aprobación de PostgreSQL para el piloto (D-45, A-08)

El alumno confirmó la revisión con «revisado». Se adopta PostgreSQL 17.12 de
Debian y la configuración probada como punto de partida del piloto.
La captura a 1 Hz y los resultados después del reinicio quedan en la evidencia
de 3.6. [ADR-007](decisiones/ADR-007-postgresql.md) · [Factibilidad](factibilidad.md)

### Para defender

1. **¿Qué comprobó el reinicio?** Las seis visitas siguieron disponibles y las
   dos consultas devolvieron las salidas esperadas después de reiniciar el servidor. [Ensayo](../results/raw/factibilidad/postgres/edge-a-20261127/ensayo.txt)
2. **¿Por qué registrar PSS además de RSS?** PostgreSQL usa varios procesos. El
   PSS reparte las páginas compartidas y evita contarlas completas por proceso.
   El ensayo tomó una lectura de PSS por ventana. [Mediciones](factibilidad.md)

## 2026-11-27 — Auditoría de los ensayos de MongoDB (T-04, paso 3.7)

Se cotejaron cinco capturas contra los SHA-256 registrados en la Pi y se
comprobó por USB que Raspberry A quedó libre de ambos motores. Los ensayos
previos cubren persistencia, reposo y las consultas sintéticas. Falta dejar
reproducibles la preparación y limpieza del montaje comunitario.
[Auditoría de evidencia](factibilidad.md#auditoría-de-evidencia-de-mongodb--paso-37)

## 2026-11-27 — Ciclo reproducible de MongoDB (T-04, paso 3.7)

Se fusionaron los PR #22 a #25. El montaje comunitario de ADR-006 se
preparó con scripts versionados, se verificó por USB y se retiró tras
exportar los logs. Las seis visitas persistieron y cada consulta pasó
72 repeticiones. Las capturas previas conservan las mediciones de memoria.
El resultado de 3.7 queda para revisión del alumno.
[Factibilidad](factibilidad.md) · [Procedimiento](../provision/mongo/README.md)

## 2026-11-27 — Revisión de 3.7 y propuesta de la etapa 4 (T-04, T-06, T-07)

El alumno confirmó «revisado, continuamos» tras el ensayo de MongoDB por USB.
Se comprobó que el PR #26 está integrado en `develop` y que coinciden los
SHA-256 de las capturas exportadas de ambos motores. Se documentaron los
criterios de factibilidad para la auditoría de cierre y la propuesta de dataset,
con A-09 y A-10 pendientes de decisión. [Criterios de cierre](../context/etapas/etapa-3.md#evidencia-para-la-revisión-de-cierre) · [Plan de la etapa 4](../context/etapas/etapa-4.md)

## 2026-11-27 — Validación de la etapa 4 contra el playbook (T-06, T-07)

Se cotejaron los §§4–6, 10 y 12–13 con la propuesta. Se incorporó a Q1 el
promedio por grupo que faltaba en las sondas. Se precisaron los campos del
manifiesto, el Top-1000, la documentación del uso de disco temporal y la
validación desde la Mac. ADR-001 y DV-01 cubren la adaptación a `visitas`.
[Validación de la etapa 4](../context/etapas/etapa-4.md#validación-contra-el-playbook-v13)

## 2026-11-27 — Cierre de factibilidad e inicio del paso 4.1 (T-06, A-09)

El alumno confirmó la fusión del PR #27 y pidió avanzar. Se cierra la etapa 3
y T-14 con las decisiones de factibilidad revisadas. A-07 quedó fuera del
alcance de la etapa 3 y T-04 sigue en curso para el aprovisionamiento general.

Para A-09 se propone conservar los pacientes completos en tamaños anidados
de 1 000 a 50 000 visitas. Se comprobó la lógica de los cinco cortes exactos
y la pertenencia de pacientes con 32 semillas. La comprobación se hizo en la
Mac y corresponde al diseño del generador. El dato formal se generará en 4.2.
[Propuesta ADR-008](decisiones/ADR-008-subconjuntos-visitas.md)

### Para defender

1. **¿Por qué se consideraron factibles ambos motores?** En Raspberry A
   conservaron las seis visitas tras reiniciar, pasaron las sondas de Q1 y Q2
   y se verificó la limpieza de cada montaje. [ADR-006](decisiones/ADR-006-mongodb.md) ·
   [ADR-007](decisiones/ADR-007-postgresql.md) · [Evidencia](factibilidad.md)
2. **¿Qué queda por verificar con el dataset?** La equivalencia de las consultas
   formales por tamaño y las diferencias de rendimiento bajo carga. Las sondas
   cubrieron los casos sintéticos pequeños. [T-06 y T-07](../context/etapas/etapa-4.md)

## 2026-11-27 — Aprobación de los subconjuntos (A-09, D-46)

El alumno confirmó «revisado y aprobado». Se cierra A-09 con los cinco cortes
exactos por paciente, periodo sintético fijo y orden reproducible por tramo.
[ADR-008](decisiones/ADR-008-subconjuntos-visitas.md)

## 2026-11-27 — Generador y manifiestos de visitas (T-06, paso 4.2)

Se implementó el ADR-008 con semilla de referencia `20261127`. Dos ejecuciones
independientes en la Mac produjeron los mismos archivos y manifiestos para
los cinco cortes. La exportación aislada de 10 000 visitas coincidió con la
exportación completa. Se verificaron los SHA-256, tamaños, prefijos, IDs
únicos, historiales completos, cobertura de los 48 meses y recuentos de los
filtros. Los cinco tamaños contienen 48 grupos de Q1. Los candidatos de Q2
fueron 189, 958, 1 912, 4 658 y 9 280, en orden de tamaño. Son recuentos de
datos sintéticos. Servirán para A-10. Los bytes almacenados y la equivalencia
entre motores se verificarán en los pasos de carga y consultas.
[Generador](../dataset/README.md) · [Manifiestos](../dataset/manifiestos/)

## 2026-11-27 — Revisión del generador y análisis de Q2 (T-06, T-07, A-10)

El alumno confirmó la revisión de 4.2. Los PR #28 y #29 están fusionados
en `develop`. Se cotejaron los SHA-256 de los cinco tamaños y se recontaron
las candidatas de Q2. Se propone conservar el Top-1000 y el periodo de
2026 UTC. Con 1 000 y 5 000 visitas se devuelven todas las candidatas
ordenadas. Con 10 000 o más, el límite recorta el resultado. El efecto
en el plan, la memoria y el I/O sigue pendiente de comprobar en la Pi.
[Propuesta de A-10](decisiones/ADR-009-top-1000.md)

## 2026-11-27 — Aprobación de A-10 y consultas formales (T-06, T-07, paso 4.4)

El alumno confirmó «aprobado». D-47 cierra A-10 con el Top-1000 y el periodo
UTC de 2026. Se implementaron carga con verificación SHA-256, índices de
estado y fecha, Q1 con suma, promedio y conteo, Q2 y el comparador de salidas.

Se probó desde la Mac por túnel SSH sobre Ethernet USB, en Raspberry A y
con un motor instalado a la vez. El caso sintético independiente incluyó
1 006 visitas, 1 003 candidatas y un empate de IMC en el corte. Ambos
motores coincidieron en los tres agregados de Q1 y en las 1 000 posiciones
de Q2. También se confirmaron las salidas esperadas del caso y se rechazaron
capturas incompletas y promedios incorrectos. Los planes y la configuración
quedaron guardados. Se retiraron ambos montajes y los directorios temporales.
El paso 4.5 verificará las consultas con los tamaños formales del dataset.
[ADR-009](decisiones/ADR-009-top-1000.md) · [Equivalencias](equivalencias-orders.md) · [Evidencia de fronteras](../results/raw/validacion/fronteras-edge-a-20261127/)

## 2026-11-27 — Equivalencia en Raspberry A con el dataset formal (T-06, T-07, paso 4.5)

El alumno revisó 4.4. Se verificó que los PR #30 y #31 quedaron fusionados.
Desde la Mac por USB se cargaron los cinco tamaños en Raspberry A, un motor
a la vez. Se cotejaron los SHA-256 del NDJSON, los ID insertados y las
salidas completas de Q1 y Q2. Ambos motores coincidieron con un cálculo
independiente sobre el archivo y entre sí. Q1 devolvió 48 grupos en cada
tamaño. Q2 devolvió 189, 958, 1 000, 1 000 y 1 000 filas en orden de volumen.

En Q2, MongoDB registró cero derrames y PostgreSQL usó quicksort en
1 000, 5 000 y 10 000 visitas y top-N heapsort en 25 000 y 50 000, todos en
memoria. Se guardaron el tamaño de tabla o colección y sus índices después
de sincronizar a disco. Los resultados verifican la equivalencia funcional.
Los límites operativos bajo carga siguen pendientes del piloto.
[Validación](../results/raw/validacion/dataset-edge-a-20261127/) ·
[Resumen](../results/raw/validacion/dataset-edge-a-20261127/resumen.json)

## 2026-11-27 — Cierre de etapa 4 e investigación previa al piloto (T-06, T-07, A-11)

El alumno confirmó la fusión del PR #32. Se registró el cierre de la etapa 4
y de T-06 y T-07. Los cinco tamaños tienen consultas funcionalmente
equivalentes, hashes, planes y tamaño almacenado.
[Validación](../results/raw/validacion/dataset-edge-a-20261127/)

El alumno pidió comprobar una recomendación de apagar la Pi diez segundos
escuchada en clase. Se revisaron el playbook y las fuentes primarias sobre
caché y control térmico. Se propone mantener la Pi encendida entre
repeticiones, con warm-up y cooldown controlados. El alumno revisará la
propuesta y A-11 queda abierta hasta el piloto.
[Plan de etapa 5](../context/etapas/etapa-5.md)

### Para defender

1. **¿Cómo se verificó la equivalencia?** Ambos motores cargaron el mismo
   NDJSON por tamaño. Coincidieron las filas, el orden de Q2 y los hashes
   de salida. [Validación](../results/raw/validacion/dataset-edge-a-20261127/)
2. **¿Qué distingue el recorte de Q2 del método de ordenamiento?** Q2
   recortó desde 10 000 visitas. En ese tamaño PostgreSQL todavía usó
   quicksort. Usó top-N heapsort desde 25 000. El plan y el tamaño
   determinan la ejecución. [ADR-009](decisiones/ADR-009-top-1000.md) ·
   [Resumen de planes](../results/raw/validacion/dataset-edge-a-20261127/resumen.json)

## 2026-11-27 — Runner mínimo en Raspberry A (T-08, T-09, paso 5.1)

El alumno confirmó la revisión del plan y el PR #33 está fusionado.
Se ejecutó una corrida instrumental de MongoDB con Q1, 1 000 visitas,
un cliente desde la Mac y túnel USB. Se cotejó el hash canónico de 4.5
en el warm-up y las 223 respuestas medidas coincidieron con la salida
validada. Se verificaron las 35 columnas contra el playbook y se
recalcularon P50, P95, P99 y throughput a partir de las latencias y
los tiempos crudos. Doce muestras de 1 Hz quedaron dentro de la ventana.
Se comprobó el mismo arranque, sin incremento del contador OOM y con
flags `0x0` en la ventana. Se retiró el montaje y sus archivos temporales.
La repetibilidad y la concurrencia se comprueban en los siguientes pasos.
[Corrida](../results/raw/20261127T173714Z-d9eeaf26/) · [Runner](../runner/README.md)

## 2026-11-27 — Estimación de la matriz final y cierre de sesión (etapa 6, T-09)

Se estimó la duración de la matriz final: 300 corridas por Raspberry con dos motores (150 por motor).
Con un ciclo de ~1.5, ~4.5 y ~7 min resultan ~7.5 h, ~22 h y ~35 h; solo con PostgreSQL y ~4.5 min,
~11 h. Son supuestos del asistente, no medidas: la duración real depende de A-11 (piloto, paso 5.3) y
no incluye cargas de dataset, cambio de motor ni reintentos. En 5.1, Q1 con 1 000 visitas y un cliente
rindió ~18.6 consultas/s ([corrida](../results/raw/20261127T173714Z-d9eeaf26/)).
Al cerrar se halló el `HANDOFF.md` local desfasado (seguía en la etapa 2) y se reconstruyó desde
`git log`, `gh pr list` y `context/kg.json`: etapas 3 y 4 cerradas, etapa 5 en 5.1 con el PR #34 abierto.
Raspberry A no respondió por `ssh edge-a-usb` al cierre (se asume apagada). Sin cambios de código ni de
resultados.

## 2026-11-27 — Concurrencia y recuperación del runner (T-08, T-09, paso 5.2)

Se confirmó la fusión del PR #34. Se añadió una campaña con clientes
independientes, control de telemetría en vivo y estados persistentes.
En Raspberry A por USB, Q1 de MongoDB con 1 000 visitas registró seis
respuestas antes de cortar el túnel de datos. La reanudación completó
1, 2 y 5 clientes. El tercer lanzamiento conservó el CSV byte por byte
y los cuatro intentos. Se recalcularon los percentiles y el throughput.
Se retiró el montaje. Los umbrales instrumentales se revisarán en A-11.
[Evidencia](../results/raw/recuperacion/edge-a-20261127/) · [Runner](../runner/README.md)

## 2026-11-27 — Piloto de dos motores en Raspberry A (T-08, T-09, paso 5.3)

El alumno confirmó la revisión de 5.2 y el PR #35 está fusionado. Se ejecutó
el piloto con 1 000 y 50 000 visitas, Q1 y Q2 y tres repeticiones por celda.
Los dos motores se montaron y retiraron por separado. Las 48 corridas
completaron la validación sin OOM, reinicio ni avisos del firmware.
Se recalcularon P50, P95, P99 y throughput desde las latencias crudas.
La menor muestra de Q1 en 50 000 fue de cinco respuestas en 12 s de
medición nominal. El ADR-010 propone ventanas por tamaño y consulta
y una matriz inicial de 80 corridas válidas. A-11 queda para revisión.
[Resumen](../results/raw/piloto/edge-a-20261127/resumen.json) ·
[ADR-010](decisiones/ADR-010-matriz-del-piloto.md)

## 2026-11-27 — Cierre del piloto y plan de la matriz (T-08, T-09, D-48)

El PR #36 quedó fusionado. Se repitió la auditoría de las 48 corridas
y el alumno indicó continuar. D-48 cierra A-11 con 16 celdas y cinco
repeticiones válidas por celda en Raspberry A. El plan de etapa 6
especifica cuándo revisar las primeras repeticiones y cómo tratar
los intentos parciales. El inicio de 6.1 queda sujeto a revisión del plan.
[ADR-010](decisiones/ADR-010-matriz-del-piloto.md) ·
[Plan de etapa 6](../context/etapas/etapa-6.md)

### Para defender

- **¿Por qué 80 corridas?** La matriz de D-48 cruza dos motores y dos
  consultas con cuatro combinaciones de tamaño y concurrencia. Cinco
  repeticiones válidas por celda satisfacen el mínimo del playbook §4.
- **¿Por qué 300 s para Q1 en 50 000 visitas?** La menor tasa del piloto
  fue 0,408 consultas/s. A esa tasa se esperan unas 122 respuestas en
  300 s. La primera repetición verificará esa ventana con el protocolo
  final y se registrará el tamaño efectivo de la muestra.
  [Evidencia](../results/raw/piloto/edge-a-20261127/resumen.json) ·
  [ADR-010](decisiones/ADR-010-matriz-del-piloto.md)

## 2026-11-27 — Configuración y pausa de la matriz (D-48, 6.1)

El alumno revisó el plan de la etapa 6 y el PR #37 se fusionó. Se
versionaron las ventanas y las versiones de motor en `runner/final.yaml`.
Se verificó el punto de entrada con los pares de tamaño y consulta,
recibos incorrectos, un corte simulado, relanzamiento en pausa,
aprobación por identificador, bloqueo y avance 1 → 2 → 5 sin duplicados.
Raspberry A respondió por USB. El preflight observó 39,2 °C, flags
`0x0` e intercambio desactivado. Quedan por montar el primer motor
y verificar las ventanas completas bajo carga real.
[Uso del runner](../runner/README.md#matriz-final-en-raspberry-a-61) ·
[Plan de etapa 6](../context/etapas/etapa-6.md)

## 2026-11-27 — Primera repetición de la matriz final (6.1)

Se fusionó el PR #38. El alumno indicó continuar tras revisar la pausa
y la posibilidad de retomar desde los archivos de la Mac. Se montó
MongoDB 7.0.40 por USB y se verificó el dataset de 1 000 visitas.
La primera repetición de Q1 con un cliente terminó con validación
correcta y el runner quedó en pausa. Se cotejaron la huella, el tiempo,
las latencias, el throughput y la telemetría. MongoDB quedó activo
para reanudar el mismo bloque.
[Evidencia](../results/raw/matriz/edge-a-20261127/)

## 2026-11-28 — Anexo del extra de capacidad (T-10)

Se cotejaron las matrices de la campaña con los metadatos individuales y se generaron tablas y curvas de volumen y concurrencia. Q1 presentó resultados mixtos al aumentar el volumen en ambos motores. La atribución del límite considera la fase del timeout, el techo de conexiones y las lecturas disponibles de memoria. [Anexo y evidencia](../report/anexo-capacidad.md)

## 2026-11-28 — Volumen alto con concurrencia (T-10)

El alumno aprobó un ensayo breve de Q2 sobre el corpus de 400 000 visitas con MongoDB. El control y los cuatro escalones adicionales completaron sus ventanas. El contador OOM se mantuvo en cero. Se retiró el montaje y se conservó el registro del kernel. [Diseño, resultados y datos](../report/prueba-presion-memoria.md)

## 2026-11-28 — Agotamiento de RAM con carga sintética (T-10, D-49)

El alumno solicitó buscar un OOM. La primera comprobación detectó que el intérprete de la Pi carecía de Time::HiRes. Con la pausa del intérprete base, el ensayo sintético completó el último escalón, agotó la memoria en el siguiente y el kernel mató el proceso preferente. La Pi respondió por USB con el mismo identificador de arranque. [Anexo](../report/oom-sintetico.md) · [Evidencia](../results/raw/oom-sintetico/edge-a-20261128)

## 2026-11-28 — Agregación de alta cardinalidad en MongoDB (T-10)

La calibración con un cliente completó los dos primeros prefijos. El siguiente intento perdió telemetría y dejó de responder por SSH. Se preservaron los registros capturados por la Mac y se documentó la causa como indeterminada. [Resultados](../report/oom-mongodb.md)

### Reanudación del ensayo de MongoDB

El alumno reconectó la Pi. El arranque anterior carecía de diario persistente. Se retiró el montaje y se repitió el prefijo de 100 000 con captura al disco de la Pi. La consulta aislada completó la verificación y se perdió acceso durante la ventana continua con un cliente. Se preservó la evidencia local y se detuvo la escalada. [Anexo](../report/oom-mongodb.md)

SSH volvió en el mismo arranque. El contador final de OOM quedó en cero. Se verificó que el montaje temporal fue retirado y quedó documentada la pérdida de acceso como el primer fallo operativo de la reanudación. [Comprobación posterior al fallo](../results/raw/oom-mongodb/edge-a-20261128-reanudado/comprobacion-final.txt)

## 2026-11-28 — Cierre comparativo de presión de memoria (T-10)

MongoDB completó el control concurrente con un cliente. Con dos clientes se perdió la telemetría y se recuperó el acceso en un nuevo arranque. En PostgreSQL con el perfil original, el primer fallo registrado fue por plazo. En un montaje independiente se aumentó `work_mem` por sesión y el kernel confirmó un OOM global con dos clientes tras completar la ventana con uno. Se verificó la limpieza del montaje. [Anexo y resultados](../report/oom-comparativo.md)

## 2026-11-28 — Búsqueda de OOM de MongoDB con netconsole (T-10)

La Mac recibió un marcador del kernel por UDP antes de aplicar carga y marcadores para ambos escalones. Con 50 000 visitas, el control de un cliente completó la ventana. Con dos se perdió la telemetría y se detuvo la escalada. La captura recibida deja sin confirmar un OOM de MongoDB. [Tabla y crudos](../report/oom-mongodb-verificado.md)

## 2026-11-28 — Recuperación de la evidencia local de MongoDB (T-10)

SSH se recuperó en el mismo arranque. El kernel local confirmó la muerte por OOM del proceso de MongoDB tras la interrupción inicial. Se conservó la diferencia entre las marcas temporales y se verificó la limpieza. [Anexo](../report/oom-mongodb-verificado.md)

## 2026-11-28 — Revisión crítica del reporte V1 y limpieza de worktrees (T-11)

Se regeneró el reporte y el consolidado sin diferencias. La revisión encontró afirmaciones
exageradas, cifras escritas a mano y una tabla de ocupación no comparable; cada corrección quedó en
un commit de `feature/T-11-reporte-v1` y la de ocupación como D-50. Los catorce cambios se resumen en
la [auditoría](../ia/auditorias/reporte-v1.md). Se retiró el worktree `EDGE-DB-reporte-v1` tras
commitear su contenido y nueve worktrees de `/tmp` con ramas ya fusionadas. Los cambios pendientes del
checkout principal (registro de la sesión del 2026-11-27) se commitearon en la misma rama.
Revisión del alumno pendiente.

## 2026-11-28 — Cierre de T-10 y T-11 (etapa 6)

El alumno revisó el reporte final y confirmó el cierre de T-10 y T-11. Para T-10 se regeneró todo
desde `develop` limpio con `python -m report.generar`: las tablas y figuras salieron idénticas a las
versionadas, y el texto del PDF recompilado también (solo cambió la fecha de creación). Para T-11, el
PDF compila con los datos reales de la Raspberry A en 13 páginas. Antes del cierre se aplicaron las
correcciones de D-51 a D-55, cada una con su auditoría. El criterio de T-11 en el plan se escribió antes
de tener datos y se actualizó.
[Reporte](../report/main.pdf) ·
[Auditoría de la revisión externa](../ia/auditorias/2026-11-28-revision-externa.md) ·
[Decisiones](../context/decisiones.md)

### Para defender

**T-10 · Análisis**

1. **¿Cómo demuestras que ninguna cifra del reporte se ajustó a mano?** `report/generar.py` consolida
   los CSV crudos de `results/raw/matriz/edge-a-20261127-v2` y escribe todas las tablas, figuras y
   cifras en `report/generados/`. El `.tex` solo usa macros (regla 4, ADR-003). Si la matriz está
   incompleta, o si un subconjunto no coincide con su huella SHA-256, el generador se detiene (D-51).
   El 2026-11-28 se regeneró todo desde `develop` y salió idéntico a lo versionado.
2. **¿Tus consultas mataron a MongoDB por falta de memoria?** No se puede afirmar. El kernel confirmó el
   OOM de `mongod` 2 h 17 min 33 s después de iniciar el escalón de dos clientes, cuando ya habían
   terminado la ventana y los plazos de los clientes. El contador del kernel ya traía en ese arranque el
   OOM previo de PostgreSQL. El reporte confirma la muerte por falta de memoria, pero no la atribuye a
   las agregaciones medidas. El OOM de la placa se caracterizó por separado con una carga sintética
   (D-49). [Cronología](../report/oom-mongodb-verificado.md)
3. **Si PostgreSQL es más rápido en Q2, ¿por qué deja de responder desde 125 000 visitas?** El límite
   lo marca el plazo de 5 s por consulta (`QueryCanceled`), no una caída del motor ni un OOM. Al pasar
   de 50 000 a 100 000 visitas, el P95 se multiplicó por 3,9. La telemetría descarta la memoria (324 MB
   disponibles en ambos volúmenes) y la microSD (como máximo 0,34 MB leídos). Las corridas ocuparon un
   solo núcleo con los dos volúmenes, así que eso tampoco explica el salto. Un cambio de plan sería
   compatible, pero no se capturó el plan con 100 000 visitas (D-55).

**T-11 · Reporte**

1. **¿Dónde están los tres niveles de análisis que pidió el profesor?** El exploratorio presenta qué hay
   y qué falló: 80 corridas válidas en 16 celdas y la campaña excluida, comparada con la final (fue
   0,9 % y 4,8 % más lenta). El descriptivo da las tablas de rendimiento y recursos con mediana, IQR y
   n por celda. El diagnóstico explica el porqué con evidencia: ordenamiento externo en Q1 y *top-N
   heapsort* en Q2 según los planes de ejecución, y la sección «Qué cambió al escalar» con la
   telemetría. Las hipótesis sin verificar están marcadas como tales.
   [Instrucciones del profesor](README.md#fuentes)
2. **¿Por qué MongoDB ocupa 7,1 veces menos disco que PostgreSQL?** La cifra compara datos más índices
   después de sincronizar: `fsync` en MongoDB y `CHECKPOINT` en PostgreSQL, medidos en la validación del
   paso 4.5 con los mismos subconjuntos de la matriz (D-51). La primera tabla se había medido antes de
   sincronizar y no era comparable (D-50, reemplazada). El reporte no atribuye una causa: la compresión
   de WiredTiger sería compatible, pero no se aisló.
3. **¿Por qué no comparas la placa con y sin disipador?** El reporte caracteriza solo la Raspberry A
   asignada (D-52, D-54). Además, el playbook §11 advierte que comparar A con disipador contra B sin
   disipador confunde el efecto del disipador con la identidad de cada placa. Por eso no se atribuye
   ningún efecto a la carcasa. Lo que sí se documenta: en las 80 corridas el firmware marcó
   `throttled=0x0`, sin limitación térmica ni subvoltaje.

## 2026-11-28 — Cierre de T-12: runbook sin acceso a la Pi (D-57)

Sin acceso a la placa, el alumno eligió cerrar T-12 con un runbook verificado sin volver a ensayarlo
(D-57). `protocol/runbook-dia-pi.md` cubre la matriz formal en ocho fases, desde preparar la Mac y la
microSD hasta consolidar los resultados. Cada paso cita su script y la evidencia de una ejecución real
en la Raspberry A. Lo que no tiene registro está marcado como [sin registro] o [propuesta].

Verificación en la Mac: los 38 bloques de shell tienen sintaxis válida, existen todos los enlaces y sus
anclas, el corpus regenerado reproduce las huellas de los manifiestos, y `runner.consolidar` y el conteo
de `status` funcionan sobre la matriz v2. Hubo tres lecturas en frío con un agente sin contexto:

- la primera dejó 21 preguntas abiertas y 11 contradicciones;
- la segunda encontró dos errores que habrían hecho fallar el runbook: nombres de paquetes codificados
  por `curl -O` y el `%` sin duplicar del alias SSH;
- la tercera no encontró preguntas bloqueantes.

La verificación también encontró que `report/generar.py` tiene escritas las rutas de esta campaña y
que el ensayo de capacidad no registró los ajustes efectivos de PostgreSQL. Las dos cosas quedaron como
limitaciones del runbook. El alumno aprobó el cierre.
[Runbook](runbook-dia-pi.md) · [Análisis de T-12](../context/etapas/etapa-6.md)

### Para defender

1. **El plan pedía un ensayo de punta a punta en la Pi. ¿Cómo cerraste T-12 sin ella?** Desde el
   2026-11-28 no hay acceso a la placa, así que el criterio cambió con D-57. Cada paso cita la evidencia
   de una ejecución real en la Raspberry A y los comandos se verificaron en la Mac. Tres lecturas en
   frío comprobaron si otra persona podría seguirlo:
   - la primera dejó 21 preguntas abiertas;
   - la segunda encontró dos errores que habrían hecho fallar el runbook (la descarga de paquetes y el
     `%` del alias SSH);
   - la tercera no encontró preguntas bloqueantes.

   El runbook declara que no se volvió a ensayar en la placa.
2. **¿Qué partes del procedimiento no están respaldadas por un registro?** Hay pasos marcados como
   [sin registro]: el arranque persistente de `mongod` para la matriz y la preparación de DietPi después
   del primer arranque. Otros son [propuesta]: la configuración de PostgreSQL por TCP con el rol
   `edge_experimento`, el usuario `edge` y la verificación de la huella SSH. Lo que sí está registrado:
   - las 25 URL y los SHA-256 de los paquetes de PostgreSQL;
   - los ajustes efectivos de PostgreSQL, guardados en la validación;
   - los preflight y los registros de limpieza de la matriz v2.

   El runbook pide registrar desde ahora los ajustes de PostgreSQL en cada campaña, porque el ensayo de
   capacidad no lo hizo y ADR-007 lo exige.
   [Paquetes](../results/raw/factibilidad/postgres/edge-a-20261127/) ·
   [Ajustes efectivos](../results/raw/validacion/dataset-edge-a-20261127/visitas-50000/postgres-resultados.json)
3. **Si alguien repite el experimento, ¿obtiene tu mismo reporte?** No en automático. Con una campaña
   nueva, la fase 8 produce el consolidado y las figuras con `runner.consolidar` y `runner.graficar`.
   `report/generar.py` tiene escritas las rutas de esta campaña, de la validación y de los ensayos de
   capacidad, presión de memoria, OOM y selección del SO. Además:
   - `provision/postgres/limpiar.sh` exige el hostname `edge-a` y exactamente 25 paquetes;
   - DietPi y PostgreSQL pueden haber cambiado de versión.

   El runbook declara todo esto como limitaciones. Con los datos versionados, en cambio, el reporte se
   regenera idéntico sin la Pi (cierre de T-10).

## 2026-11-28 — Cierre de T-04 y T-13 (D-58, D-59, D-60)

El alumno revisó los criterios de las dos tareas y aprobó cerrarlas con la desviación declarada
(D-58).

- **T-04:** se cumplió el ciclo instalar → humo → limpieza → otro motor, con los logs exportados, en
  la factibilidad del 2026-11-27, y se repitió en la matriz v2. No existen `bootstrap.sh` ni
  `configurar.sh`; sus pasos están en el runbook.
- **T-13:** hay tabla comparativa, ADR-005 y la imagen fijada. No hay script de ajustes, porque el
  único ajuste aplicado fue quitar el swap.

Con D-59 se registró la política del SO aplicada en toda la matriz, que cierra A-03. D-60 deja fuera
del alcance el motor documental alternativo y cierra A-07.
[Factibilidad de MongoDB](../results/raw/factibilidad/mongo/edge-a-20261127/) ·
[Factibilidad de PostgreSQL](../results/raw/factibilidad/postgres/edge-a-20261127/) ·
[Selección del SO](sistema-operativo.md)

### Para defender

**T-04 · Aprovisionamiento**

1. **¿Cómo garantizas que nunca hubo dos motores activos a la vez?** `verificar_limpieza.sh` comprueba
   cuatro cosas: que no haya procesos `mongod`, `mongos` ni `postgres`; que no haya paquetes de ninguno
   de los dos motores; que los puertos 5432, 27017 y 27018 estén libres; y que no haya servicios de
   ninguno. `instalar.sh` lo ejecuta antes de instalar, y su salida quedó en cada registro de
   instalación y de limpieza. En la matriz v2, el retiro de MongoDB quedó en el commit `1189c15` a las
   23:01 UTC, y la primera corrida de PostgreSQL empezó a las 23:02 (regla 8).
2. **¿Por qué MongoDB no se instaló como paquete oficial?** El binario oficial de MongoDB ≥ 5.0 exige
   ARMv8.2-A. El Cortex-A53 de la Zero 2 W es ARMv8.0, y el binario oficial terminó con «instrucción
   ilegal» (ADR-006). Se usó la build comunitaria 7.0.40 con `libssl1.1` de Debian. Sus SHA-256 se
   comprueban en la Mac y otra vez en la Pi. Se monta en una carpeta temporal en `/var/tmp`, sin
   paquetes, así que retirarlo es borrar esa carpeta y verificar la limpieza.
3. **¿Qué no entregaste de lo que pedía el plan?** `bootstrap.sh` y `configurar.sh`. El criterio de
   cierre, el ciclo completo con logs exportados, sí se cumplió en la factibilidad y se repitió en la
   matriz v2. Esos pasos se hicieron a mano y el runbook los marca como [sin registro] o [propuesta].
   No se escribieron después porque, sin la Pi, serían scripts nunca ejecutados (D-58).

**T-13 · Sistema operativo**

1. **¿Por qué DietPi?** Dejó más memoria libre para el motor. Las medianas de memoria disponible en
   reposo, en tres arranques por sistema, fueron:
   - DietPi: 403,7 a 404,0 MiB;
   - Raspberry Pi OS Lite: 274,0 a 276,9 MiB;
   - Ubuntu: 225,1 a 226,5 MiB.

   Los tres cumplieron los criterios de descarte: 64 bits, glibc, PostgreSQL en sus repositorios y
   soporte oficial de la Zero 2 W (ADR-005).
2. **¿La comparación fue justa?** No del todo, y está declarado. DietPi tenía un archivo de swap
   durante la selección, Ubuntu se midió con los temporizadores de APT pausados (D-39) y cada sistema
   reconoció distinta cantidad de RAM. La diferencia es de unos 127 MiB, y se mantuvo al medir DietPi
   sin swap: mediana de 405,0 MiB en 120 muestras (D-41). Ninguna de esas condiciones invierte el
   resultado.
3. **¿Por qué la matriz corrió sin swap?** El swap en la microSD comparte E/S con la base de datos y
   habría mezclado la paginación con las escrituras que se miden. Sin swap, cuando la memoria se agota,
   el kernel mata un proceso en vez de paginar; eso es lo que registraron los ensayos de OOM. La misma
   política se aplicó a los dos motores (D-41, D-59).

## 2026-11-28 — Correcciones del reporte V1 sin acceso a la Pi (T-11, D-51 a D-55)

Sin acceso a la placa, el alumno pidió que el reporte no tuviera huecos. Los cambios, cada uno con su
auditoría de afirmaciones y fusionado por el alumno:

- **Ocupación:** se compara entre motores con la medición posterior a la sincronización de la
  validación, que usa los mismos subconjuntos que la matriz (D-51, PR #85).
- **Fila M4:** describe solo la placa usada, y A-12 se cerró (D-52, PR #86).
- **Gobernador de frecuencia:** se quitó la frase, porque el profesor lo mide por separado (D-53, PR #87).
- **Nombre de la placa:** el texto dice «la placa», y la sección 2 la identifica como la Raspberry A
  del playbook (D-54, PR #88).
- **Revisión externa con ChatGPT** (D-55, PR #89):
  - el salto de PostgreSQL Q2 se acotó con telemetría;
  - la campaña excluida se comparó con la final;
  - se aclararon RSS y las ventanas;
  - se agregaron el objetivo y un glosario.

Siguen como límites declarados las escrituras de PostgreSQL en Q1, la temperatura ambiente y la energía
(DV-02).
[Auditoría de la revisión externa](../ia/auditorias/2026-11-28-revision-externa.md)

## 2026-11-28 — Preparación del repositorio para publicarlo (D-56)

Revisión previa a la publicación:
- gitleaks no encontró secretos en el historial;
- no hay rutas personales ni ubicación GPS en las fotos.

Se escribieron un README de presentación, las licencias MIT (código) y CC BY 4.0 (reporte, documentación
y datos) y `CITATION.cff`, y se borraron 89 ramas ya fusionadas (PR #90). La sección de uso de IA del
reporte declara la revisión con ChatGPT. Las 35 entradas del registro de IA con la revisión humana
pendiente recibieron una nota de cierre factual (PR #94).

## 2026-11-28 — Release v1.0.0 de la entrega

El alumno fusionó `release/1.0.0` en `main` (PR #95), con `CITATION.cff` en versión 1.0.0 y
`CHANGELOG.md`. Se creó la etiqueta anotada `v1.0.0` sobre `main` y se volvió a integrar `main` en
`develop` (PR #96). La descripción y los temas del repositorio quedaron en inglés en GitHub.

El alumno hizo público el repositorio por decisión propia. Incluye la captura del chat con el profesor
y el playbook del curso.
[Cambios](../CHANGELOG.md)

## 2026-11-28 — CSV único de mediciones (T-10, D-61)

Para la entrega en Classroom, el alumno pidió un solo CSV de mediciones (playbook §12.1).
`runner/exportar_csv.py` une los ocho `matriz.csv` de la matriz v2 en
`results/processed/edge-a-20261127-v2.csv`.

Comprobaciones:
- tiene 80 filas, 40 por motor, todas `completed`;
- usa las 35 columnas de §12.2, validadas contra `CSV_COLUMNAS`, con las de energía vacías por DV-02;
- sus filas son idénticas a las de los archivos de origen;
- la salida es reproducible byte a byte.

[CSV](../results/processed/edge-a-20261127-v2.csv) · [Exportador](../runner/exportar_csv.py)
