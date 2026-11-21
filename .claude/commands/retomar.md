---
description: Retoma el trabajo de EDGE-DB donde quedó la última sesión, leyendo solo HANDOFF.md
---

Retoma la sesión de trabajo de EDGE-DB. Sé económico: **no leas documentos completos**.

1. Lee **solo** `HANDOFF.md` (raíz del repo, archivo local). No leas `HISTORIAL.md`, el playbook, el plan,
   el análisis, la bitácora ni el registro de prompts.
2. Verifica el estado real con comandos baratos y compáralo con la sección «1. Estado» del HANDOFF:
   - `git branch --show-current`, `git status --short`, `git log --oneline -3`.
   - `git fetch -q && git rev-list --left-right --count develop...origin/develop` (¿`develop` local atrasado?).
   - `gh pr list --state all --limit 6` para ver qué PR se fusionaron o siguen abiertos.
   - Si hace falta el estado de decisiones o tareas, consulta `context/kg.json` con `jq` (consultas en
     `context/README.md`); no abras `context/decisiones.md` ni el plan completos.
3. Responde en pocas líneas:
   - dónde quedamos y qué cambió desde el HANDOFF (PR fusionados, trabajo sin commit, rama distinta);
   - la siguiente tarea (T-xx, etapa y paso) y si algo la bloquea (decisión pendiente, hardware, PR sin
     fusionar);
   - el plan de la tarea en pasos cortos.
   Si la tarea abre una etapa nueva y no existe `context/etapas/etapa-N.md`, el primer paso es escribir
   su análisis y plan breve para que el alumno lo apruebe.
4. **Antes de implementar, espera la confirmación del usuario** y hazle las preguntas de las
   «decisiones pendientes» del HANDOFF, cada una con su recomendación. Recuerda el modo paso a paso: un
   paso a la vez, explicado, con la forma de verificarlo y su auditoría antes de avanzar.
5. Al implementar, lee solo las fuentes de la tabla «Qué leer» del HANDOFF, con `grep -n` y lectura por
   rango (`sed -n X,Yp`). Si algo no está ahí, búscalo con `grep -rn` antes de abrir un archivo entero.
   El criterio de cierre de cada tarea está en `context/plan-implementacion.md`
   (`grep -n "### T-xx" -A 12 context/plan-implementacion.md`).

Contexto adicional del usuario (puede venir vacío): $ARGUMENTS
