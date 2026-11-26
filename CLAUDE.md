# EDGE-DB — reglas de trabajo

Experimento de **Bases de Datos en la Nube** (IT2iD, UPChiapas, 2026): caracterizar rendimiento,
estabilidad y huella de recursos de **MongoDB** y **PostgreSQL JSONB** en una **Raspberry Pi Zero 2 W**
(512 MB), un motor a la vez, considerando la condición térmica. Trabajo individual con apoyo de IA.

La entrega se **invalida** si hay código clonado o archivos copiados entre entregas, resultados falsos,
texto generado por IA sin auditar o texto genérico en el reporte. Estas reglas existen para evitarlo.

## Sesiones: retomar y cerrar

- `HANDOFF.md` y `HISTORIAL.md` viven en la raíz del repo, son **locales** (`.git/info/exclude`) y no se
  suben. El HANDOFF guarda solo lo vigente (~120 líneas como máximo); el HISTORIAL, lo que dejó de serlo.
- **Retomar** (`/retomar`, o «verifica dónde lo dejamos»): lee **solo** `HANDOFF.md` y verifica el estado
  real con `git` (rama, `status`, últimos commits) y `gh pr list`. Nunca leas `HISTORIAL.md` al retomar.
  Sigue `.claude/commands/retomar.md`.
- **Cerrar** (`/cerrar`, o cuando el usuario dé la sesión por terminada): reescribe `HANDOFF.md` con lo
  vigente, mueve lo resuelto a `HISTORIAL.md` (`## Sesión AAAA-MM-DD: tema`), completa la bitácora y
  registra el uso de IA. Sigue `.claude/commands/cerrar.md`.
- **Lectura económica:** los documentos largos (playbook, `context/plan-implementacion.md`,
  `context/analisis-inicial.md`, `ia/registro-prompts.md`, el antecedente) no se abren completos: primero
  `grep -n "^#"` o `grep -n "<término>"` para ubicar, luego lectura por rango (`sed -n X,Yp` o
  `sed -n '/inicio/,/fin/p'`). `HISTORIAL.md` se consulta igual, solo cuando una tarea lo necesita.
  Para preguntas de estado (qué decisiones siguen abiertas, de qué depende algo, dónde está) consulta
  primero `context/kg.json` con `jq` (consultas en `context/README.md`).

## Fuentes de verdad (en orden de precedencia)

1. Instrucciones del profesor y su respuesta sobre el dataset: `protocol/README.md` §Fuentes.
2. Playbook: `protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf` (§12.2 esquema CSV, §13 estructura).
3. Decisiones (ADR): `protocol/decisiones/`. Una decisión nueva se escribe **antes** de implementarla.
4. Plan: `context/plan-implementacion.md` (tareas T-01 a T-14 con criterios de cierre; etapas en §3).
   Registro de decisiones: `context/decisiones.md`; índice de todo: `context/kg.json`.
5. Análisis y supuestos: `context/analisis-inicial.md` (S1–S10, riesgos).
6. Antecedente (solo consulta, **fuera del repo**): `../Anterior experimento/Experimento/experimento/`.
   Lo útil está en `docs/bitacora.md` y `docs/decisiones.md`.

## Reglas del experimento (no negociables)

1. **Nada se copia del antecedente.** Se reutiliza el *conocimiento* (método, trampas encontradas), no los
   archivos. Todo código se escribe para este contexto (sin Docker en la Pi, sin cgroups, otro CSV).
2. **Ninguna cifra obtenida en Docker o QEMU es un resultado.** Va a `results/entorno_prueba/` y, si se
   menciona, se etiqueta como prueba del entorno.
3. **CSV con las 35 columnas exactas del playbook §12.2**, en ese orden, sin agregar ni renombrar. Lo
   adicional va en `results/raw/<run_id>/meta.json`.
4. **Cero números escritos a mano en el reporte.** Tablas y figuras se generan desde `results/`.
5. **No se eliminan corridas** fallidas ni valores extremos sin causa documentada. Una celda que no
   termina es un resultado (`interrupted`/`failed`) con su causa.
6. **Parámetros dependientes del hardware no se adivinan:** tamaños, tiempos de warm-up, medición y
   cooldown, concurrencias y umbrales viven en `runner/config.yaml` y se fijan con el piloto.
7. **Un motor no viable se reporta**, no se sustituye en silencio (playbook §7).
8. **Un motor a la vez:** ningún script deja ambos motores instalados o activos.
9. **Nada pesado en la Pi:** en la tarjeta solo corren el motor y el muestreador; todo lo demás, en la Mac.
   Si algo corre en la Pi, se mide su overhead.
10. **Texto del reporte:** cada afirmación cita su evidencia (tabla, figura, archivo de `results/`). Antes
    de dar por terminada una sección, pásala por el agente `auditor-reporte`. Prohibidas las conclusiones
    genéricas («Mongo es mejor», «depende del caso») sin la condición y el dato que las sostienen.

## Trabajo paso a paso (aprendizaje y auditoría)

El alumno construye el experimento para **aprenderlo y poder defenderlo**. El asistente no avanza por su
cuenta a través de varias tareas.

0. **Análisis y plan por etapa.** Antes del primer paso de cada etapa del plan (§3) se escribe
   `context/etapas/etapa-N.md`: objetivo, análisis (opciones, criterios, riesgos, decisiones A-xx que toca),
   plan breve de pasos y criterios de cierre. El alumno lo aprueba antes de empezar. Dentro de la etapa,
   cada paso que requiera analizar algo lleva su propio análisis corto antes de implementarse.
1. **Un paso a la vez.** Cada tarea T-xx se divide en pasos pequeños (un script, una consulta, un ADR).
   Antes de cada paso explica **qué** se va a hacer, **por qué** y qué concepto hay detrás.
2. **Mostrar, no solo hacer.** Después del paso, muestra lo creado y cómo comprobar que funciona (el
   comando a correr y el resultado esperado). Cuando sea útil, propone que el alumno lo ejecute o escriba él.
3. **Auditoría del alumno antes de avanzar.** Detente y espera su revisión. Una tarea no se da por
   cerrada sin que el alumno confirme sus criterios de cierre; esa confirmación se anota en la bitácora.
4. **Preguntas de comprensión.** Al cerrar una tarea o etapa, deja 2 o 3 preguntas que el profesor podría
   hacer sobre ella, con la respuesta basada en lo construido (sección «Para defender» de la entrada de
   bitácora). Cada respuesta cita sus IDs (ADR-xxx, D-xx, DV-xx, archivo de evidencia), nunca texto
   genérico. Se muestran primero en el mensaje de cierre y se anotan en la bitácora cuando el alumno
   confirma el cierre: el alumno estudia con ellas para defender el experimento.
5. **Commits pequeños** que el alumno pueda leer, uno por implementación (ver §Git).
6. **Ninguna decisión se pierde.** Toda decisión, incluida la menor, va a `context/decisiones.md` y a
   `context/kg.json` en el mismo commit que la implementa; las importantes llevan además su ADR.

## Cómo trabajar

- **Recomienda, no enumeres.** Cada decisión lleva opciones con pros y contras y **una** recomendación. Los
  detalles menores los decides tú y los declaras.
- **Detente y pregunta** en las decisiones que son del usuario: versión de MongoDB, formación de los
  subconjuntos del dataset, umbrales de parada, cualquier desviación del playbook y el texto diagnóstico.
- **Trazabilidad:** cita IDs en commits, ADR y reporte: `T-xx` (tareas), `ADR-xxx`, `S-xx` (supuestos),
  `M1–M5` (preguntas), `Q1/Q2`, `§n` (playbook).
- **Bitácora:** cada paso relevante va a `protocol/bitacora.md` (fecha — paso · resultado · decisión ·
  evidencia), incluidos errores y alternativas descartadas.
- **Registro de IA:** cada prompt relevante del usuario y su resultado va a `ia/registro-prompts.md`; el
  modelo usado en cada tarea, a `ia/modelos.md`. Usa la skill `registro-ia`.
- **Idioma:** documentos, comentarios y mensajes en español. Identificadores de código, nombres de archivo
  de código y columnas del CSV, como los define el playbook (inglés) o en español sin acentos.

## Git

- **Ramas (git flow):** `main` (solo entregas etiquetadas, `v0.1.0`…), `develop` (integración),
  `feature/T-xx-<descripcion-corta>` (sale de `develop` y vuelve por pull request), `release/x.y.z`,
  `hotfix/x.y.z`. Antes de tocar archivos verifica la rama; si estás en `main` o `develop`, crea la rama.
- **Una rama por paso con entregable** (`feature/T-xx-<paso>`), con PR a `develop` que se fusiona solo
  después de la auditoría del alumno.
- **Un commit por implementación:** cada commit hace una sola cosa (mover archivos, agregar una
  herramienta, escribir un ADR, registrar en la bitácora) y no mezcla temas. `context/kg.json` y
  `context/decisiones.md` se actualizan en el commit del cambio que describen.
- **Commits atómicos** en Conventional Commits en español:
  `tipo(alcance): descripción en imperativo (T-xx, ADR-xxx)`. Tipos: `feat`, `fix`, `docs`, `test`,
  `refactor`, `chore`, `perf`, `build`, `ci`, `style`, `revert`, y `data` para resultados generados.
- **Sin coautoría de IA:** los commits y PR **nunca** llevan `Co-Authored-By` de Claude ni de ninguna IA,
  ni «Generated with Claude Code». El uso de IA se documenta en `ia/`, no en los commits.
- **No hagas commit ni push sin que el usuario lo pida.** Nunca hagas push directo a `main` ni a `develop`.
- **Nunca subas secretos** (llaves SSH, contraseñas de los motores, `.env`) ni datos generados (`dataset/data/`).

## Entorno

- Mac (Apple Silicon) con Python 3.13, Tectonic y pre-commit (`brew`). Docker Desktop está instalado, pero
  nada medido en él es un resultado (ADR-003).
- Raspberry A (con carcasa metálica disipadora, prestada por el profesor) disponible desde 2026-11-19, con
  microSD ADATA 32 GB (`hardware/README.md`). Raspberry B (sin disipador): sin información aún (S3, S4, S6).
  No hay Pi simulada ni pruebas con QEMU (ADR-004): todo se prueba en la tarjeta.
- El dataset reproduce el esquema lógico de `visitas` del antecedente del alumno (Bariatría) con datos
  regenerados (ADR-001, DV-01). El alumno podría publicar un artículo después: cuidar la trazabilidad.
- **Agentes de IA:** el trabajo empezó con Claude Code y continúa con Codex desde 2026-11-26 (D-36).
  Estas reglas valen igual para cualquier agente; `AGENTS.md` explica cómo usar desde Codex lo que vive
  en `.claude/`.

## Comandos

| Qué | Comando |
|---|---|
| Activar las revisiones (una vez por clon) | `brew install pre-commit && pre-commit install` |
| Revisar todo el repositorio | `pre-commit run --all-files` |
| Validar el grafo de conocimiento | `python3 context/validar_kg.py` |

Nunca uses `git commit --no-verify` para saltarte las revisiones; si un hook falla, se corrige la causa.
Se agregan más conforme se crean (generador, runner, consolidación, reporte).
