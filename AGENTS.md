# EDGE-DB — instrucciones para Codex

Este proyecto empezó con Claude Code y continúa con Codex desde 2026-11-26 (D-36). Las reglas no cambian
con el agente: **antes de cualquier otra cosa, lee completo `CLAUDE.md`**. Es la fuente de las reglas del
experimento, el modo paso a paso, el flujo de git y lo que invalida la entrega. Este archivo solo traduce a
Codex lo que en `CLAUDE.md` depende de Claude Code.

## Lo indispensable (resumen; manda `CLAUDE.md`)

- **Paso a paso:** explica qué, por qué y el concepto; muestra cómo verificar; **espera la auditoría del
  alumno** antes de avanzar. No encadenes tareas por tu cuenta.
- **Sin coautoría de IA** en commits ni PR (ni `Co-Authored-By`, ni «Generated with…»). El uso de IA se
  documenta en `ia/`.
- **No hagas commit ni push sin que el alumno lo pida.** Nunca a `main` ni a `develop`; rama
  `feature/T-xx-<paso>` y PR. El alumno fusiona.
- **Ninguna cifra de Docker, QEMU o la Mac es un resultado** (ADR-003). Nada se copia del antecedente.
- Toda decisión va a `context/decisiones.md` y `context/kg.json` en el mismo commit (`python3
  context/validar_kg.py`). Nunca `git commit --no-verify`.
- Documentos y mensajes en español.

## Equivalencias de `.claude/` en Codex

Codex no ejecuta los comandos, skills ni agentes de Claude Code, pero son instrucciones en texto: léelas y
síguelas tal cual.

| En Claude Code | En Codex |
|---|---|
| `/retomar` | Cuando el alumno diga «retoma» o «dónde lo dejamos»: sigue `.claude/commands/retomar.md` (lee **solo** `HANDOFF.md` y verifica con `git` y `gh`). |
| `/cerrar` | Cuando el alumno dé la sesión por terminada: sigue `.claude/commands/cerrar.md` (reescribe `HANDOFF.md`, pasa lo resuelto a `HISTORIAL.md`, bitácora y registro de IA). |
| Skill `registro-ia` | Sigue `.claude/skills/registro-ia/SKILL.md`. Anota el modelo y la herramienta reales: «Codex» y el modelo que muestre la sesión, no Claude. |
| Skill `factibilidad-motor` | Sigue `.claude/skills/factibilidad-motor/SKILL.md` en la etapa 3. |
| Agente `auditor-reporte` | Antes de cerrar una sección del reporte, aplica `.claude/agents/auditor-reporte.md` como lista de revisión (solo lee y reporta; no edita). |
| `.claude/settings.json` (atribución vacía) | Revisa tú mismo que ningún commit ni PR lleve líneas de coautoría. |

`HANDOFF.md` y `HISTORIAL.md` son locales (`.git/info/exclude`): nunca `git add -f`.

## Modelo según el trabajo (D-37)

| Uso | Modelo | Esfuerzo | Trabajo |
|---|---|---|---|
| Diario | `gpt-6.2-sol` | `medium` | Scripts como `medir_reposo.sh`, bitácora, registro de IA, commits, PR, explicaciones, `/retomar` y `/cerrar` |
| Análisis y decisiones | `gpt-6.2-sol` | `high` | Plan de cada etapa, comparación de SO y A-02 (1.4), ADR y telemetría (A-05) |
| Trabajo difícil | `gpt-6.2-astra` | `high` | Diagnóstico de MongoDB en la Pi (3.1–3.3), diseño del runner (5.1–5.2), piloto (A-11) y diagnóstico del reporte (6.3) |

En un proyecto de confianza, Codex carga el modelo diario desde
`.codex/config.toml`. Para un paso autorizado de análisis o trabajo difícil, delega la
revisión técnica a un solo subagente, `analisis` o `diagnostico`, según la tabla. El
agente principal integra el resultado y espera la auditoría del alumno antes de
avanzar. En un paso mixto, aplica el perfil al análisis y conserva el diario para la
implementación rutinaria. Si el cliente no puede cargar esos perfiles o el alumno
quiere usar ese modelo en el hilo principal, indica el par de la tabla para que
pueda elegirlo en el selector de modelos. Registra el modelo y el esfuerzo que se
usaron realmente.

## Primera sesión con Codex

1. Agrega una fila a `ia/modelos.md` con el modelo exacto de Codex, la herramienta y la fecha de inicio,
   y registra la sesión en `ia/registro-prompts.md` (skill `registro-ia`).
2. Sigue `.claude/commands/retomar.md`. La siguiente tarea está en la sección 2 de `HANDOFF.md`.
