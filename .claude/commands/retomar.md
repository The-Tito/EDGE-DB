---
description: Retoma el trabajo de EDGE-DB donde quedó la última sesión, leyendo solo lo necesario
---

Retoma la sesión de trabajo de EDGE-DB. Sé económico: **no leas documentos completos**.

1. Lee **solo** `protocol/HANDOFF.md`. No leas el playbook, el plan, la bitácora ni el historial.
2. Verifica el estado real y compáralo con la sección «1. Estado» del HANDOFF:
   - `git branch --show-current`, `git status --short`, `git log --oneline -5`.
   - `gh pr list --state all --limit 6` para ver qué PR se fusionaron o siguen abiertos.
3. Responde en pocas líneas:
   - dónde quedamos y qué cambió desde el HANDOFF (PR fusionados, trabajo sin commit);
   - la siguiente tarea (T-xx) y si algo la bloquea (decisión pendiente, hardware, PR sin fusionar);
   - el plan de la tarea en pasos cortos.
4. **Antes de implementar, espera la confirmación del usuario** y hazle las preguntas de las
   «decisiones pendientes» del HANDOFF.
5. Al implementar, lee solo las fuentes de la tabla «Qué leer» del HANDOFF, con `grep -n` y lectura por
   rango. El criterio de cierre de la tarea está en `protocol/plan-implementacion.md` (búscalo con
   `grep -n "### T-xx"`).

Contexto adicional del usuario (puede venir vacío): $ARGUMENTS
