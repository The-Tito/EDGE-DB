# Modelos de IA utilizados

Registro de los modelos de IA generativa usados en el experimento, para qué y cuándo. El detalle de cada
petición está en `registro-prompts.md`; las revisiones del texto generado, en `auditorias/`.

| Modelo | Identificador | Herramienta | Periodo | Tareas |
|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code (app de escritorio) | 2026-11-15 a 2026-11-19 | Análisis del playbook y del antecedente, supuestos y riesgos, plan de implementación y plan por etapas, metodología (`CLAUDE.md`, `.claude/`, sesiones con `/retomar` y `/cerrar`), estructura del repositorio |
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code (extensión de VS Code), con búsqueda web | 2026-11-21 | Sesiones locales y carpeta `context/` con grafo de conocimiento; etapa 0 (pre-commit, `validar_kg.py`, ADR-001 a ADR-004, supuestos y desviaciones); inventario del material con identificación de piezas en fotos y `limpiar_foto.swift`; búsqueda de medidores USB y precios en México; etapa 1: análisis, investigación documental de SO con fuentes, protocolo y `medir_reposo.sh` |
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code (extensión de VS Code) | 2026-11-26 | Resumen del estado del experimento; transición a Codex (D-36): `AGENTS.md` y paso de las memorias del asistente a `CLAUDE.md` |
| GPT-6 | Identificador exacto por confirmar en la sesión | Codex | 2026-11-26 | Retomar EDGE-DB y configurar los perfiles de uso de Codex (T-01) |
| GPT-6 (Codex) | Versión exacta sin confirmar | Codex | 2026-11-26 | T-13, mediciones, elección de DietPi, verificación y cierre de sesión |
| GPT-6 (Codex) | Versión exacta sin confirmar | Codex | 2026-11-26 | T-03, inventario físico y prueba de E/S de la microSD en Raspberry A |
| GPT-6 (Codex) | Versión exacta sin confirmar | Codex | 2026-11-26 | T-03, script y verificación del inventario automático de Raspberry A |
| GPT-6 (Codex) | Versión exacta sin confirmar | Codex | 2026-11-26 | T-08, muestreador y comparación de costo en Raspberry A |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-26 | T-08, conexión, alimentación y reloj |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-26 | T-08, Fase 0 por Ethernet USB |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-27 | T-03, T-08 y T-13, integración de evidencia y cierre de sesión |
| GPT-6 (Codex) | Identificador exacto del hilo sin confirmar | Codex | 2026-11-27 | Retomar EDGE-DB, auditar y registrar el cierre de la etapa 2 (T-03, T-08), y redactar la propuesta de etapa 3 (T-04, T-14) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex, subagente `analisis` con esfuerzo `high` | 2026-11-27 | Revisión técnica del plan de la etapa 3 (T-04, T-14) |
| GPT-6 (Codex) | Identificador exacto del hilo sin confirmar | Codex con búsqueda web | 2026-11-27 | Investigación documental de MongoDB e inspección de artefactos (T-14, 3.1) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex, subagente de análisis con esfuerzo `high` | 2026-11-27 | Revisión técnica de fuentes de MongoDB en ARMv8.0 (T-14, 3.1) |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Claude Code (extensión de VS Code) | 2026-11-27 | Estimación de la duración de la matriz final y reconstrucción del estado al cerrar la sesión (HANDOFF, HISTORIAL, bitácora) |
| GPT-6.2 Astra | `gpt-6.2-astra` | Codex | 2026-11-27 | Auditoría documental de alternativas MongoDB (T-14, 3.1) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-27 | Ensayo preliminar de MongoDB en Raspberry A (T-14, 3.2) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-27 | Investigación y comprobación de PostgreSQL (A-08, 3.5) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex, subagente de análisis con esfuerzo `high` | 2026-11-27 | Revisión de fuentes de PostgreSQL (A-08, 3.5) |
| GPT-6.2 Sol y GPT-6.2 Astra | `gpt-6.2-sol`, `gpt-6.2-astra` | Codex y subagente `diagnostico` de esfuerzo alto | 2026-11-27 | Piloto de Raspberry A y análisis de ventanas de medición (T-08, T-09, A-11) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex, con revisión técnica de `analisis` con esfuerzo alto | 2026-11-27 | Cierre de A-11 y plan de la etapa 6 |
| GPT-6.2 Sol y GPT-6.2 Astra | `gpt-6.2-sol`, `gpt-6.2-astra` | Codex y subagente `diagnostico` de esfuerzo alto | 2026-11-27 | Configuración y verificación de la pausa reanudable de la matriz (6.1) |

## Configuración del asistente

El comportamiento del asistente está definido en archivos versionados, que forman parte del proceso:

| Archivo | Tipo | Función |
|---|---|---|
| `CLAUDE.md` | Reglas | Reglas del experimento, fuentes de verdad, flujo de git |
| `AGENTS.md` | Reglas | Desde 2026-11-26 (D-36): remite a `CLAUDE.md` y traduce a Codex los comandos, skills y agente de `.claude/` |
| `.codex/config.toml`, `.codex/agents/` | Configuración | Modelo y esfuerzo diarios y perfiles para análisis y diagnóstico (D-37). Se registra cada modelo al usarlo |
| `.claude/commands/retomar.md`, `cerrar.md` | Comandos | Continuidad entre sesiones con `HANDOFF.md` local (no versionado) |
| `.claude/agents/auditor-reporte.md` | Agente | Audita el reporte contra los datos medidos |
| `.claude/skills/factibilidad-motor/` | Skill | Procedimiento de factibilidad de cada motor (playbook §7) |
| `.claude/skills/registro-ia/` | Skill | Mantiene este registro |
| GPT-6.2 Astra | `gpt-6.2-astra` | Codex | 2026-11-28 | Anexo de capacidad de Raspberry A (T-10) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-28 | Ensayo de presión de memoria de Raspberry A (T-10) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-28 | Ensayo sintético de OOM global (T-10, D-49) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-28 | Calibración de la agregación de MongoDB para observar OOM (T-10) |
| GPT-6.2 Sol | `gpt-6.2-sol` | Codex | 2026-11-28 | Redacción y verificación del reporte V1 (T-11) |
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code (extensión de VS Code) | 2026-11-28 | Revisión crítica y correcciones del reporte V1, y limpieza de worktrees (T-11) |
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code (extensión de VS Code) | 2026-11-28 | Cierre de huecos del reporte V1 y correcciones de la revisión externa (T-11, D-51 a D-55) |
| Claude Opus 5.5 | `claude-opus-5-5` | Claude Code (extensión de VS Code), con agentes sin contexto para lecturas en frío | 2026-11-28 | Presentación del repositorio, cierre de T-04, T-10 a T-13, runbook (D-57) y release v1.0.0 (D-56 a D-60) |
| ChatGPT (versión no registrada) | — | ChatGPT, chat web de OpenAI usado por el alumno | 2026-11-28 | Lectura y revisión externa del reporte V1; solo emitió observaciones (T-11, D-55) |

## Criterio de uso

- El experimento se construye **paso a paso**: una tarea o subpaso a la vez, explicado, y auditado por el
  alumno antes de avanzar. Se descartó delegar la implementación completa a un modelo (2026-11-16) para
  que el alumno entienda y pueda defender cada parte.
- La IA propone; el alumno decide. Las decisiones del alumno quedan marcadas como tales en la bitácora.
- Ninguna cifra del reporte la escribe la IA: se generan desde `results/`.
- Todo texto del reporte asistido por IA pasa por el agente `auditor-reporte` y por revisión del alumno.
- A partir del 2026-11-26 el trabajo continúa con Codex (D-36) por falta de límite semanal en Claude
  Code. Cada agente se registra con su modelo y herramienta reales; las reglas de `CLAUDE.md` no cambian.
