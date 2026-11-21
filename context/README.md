# Contexto (memoria de trabajo)

Lo que guía la construcción del experimento: plan, análisis, decisiones y su trazabilidad. Se versiona.
Lo que exige el playbook §13 (ADR, supuestos, desviaciones, bitácora, runbook) sigue en `../protocol/`.

| Archivo | Contenido |
|---|---|
| `plan-implementacion.md` | Tareas T-01 a T-14 con criterios de cierre y orden por etapas 0 a 6 (§3) |
| `analisis-inicial.md` | Análisis del playbook: qué se pide, cambios respecto al antecedente, supuestos S1–S10, riesgos |
| `decisiones.md` | Registro de **todas** las decisiones: tomadas (D-xx) y abiertas (A-xx) |
| `etapas/etapa-N.md` | Análisis y plan breve de cada etapa, aprobados antes de su primer paso |
| `kg.json` | Grafo de conocimiento: índice de etapas, tareas, decisiones, supuestos y evidencias |

## Grafo de conocimiento (`kg.json`)

Es un **índice**, no una copia de los documentos: cada nodo dice qué es, en qué estado está y dónde
leerlo. Sirve para responder preguntas de estado sin abrir documentos largos.

**Nodo:** `id`, `tipo`, `titulo` (una línea), `estado`, `ruta`, `buscar` (patrón para `grep -n`) y
`fecha` cuando aplica.

| Tipo | IDs | Estados |
|---|---|---|
| `etapa` | E0–E6 | `pendiente`, `en_curso`, `cerrada` |
| `tarea` | T-01–T-14 | `pendiente`, `en_curso`, `cerrada`, `descartada` |
| `decision` | D-xx, A-xx | `abierta`, `cerrada` (A-xx ya decidida), `tomada`, `reemplazada`, `descartada` |
| `supuesto` | S1–S10 | `por_verificar`, `confirmado`, `refutado`, `resuelto`, `falso_por_diseno` |
| `evidencia` | EV-xx | `vigente` |
| `adr` | ADR-xxx | `propuesto`, `aceptado`, `reemplazado` |
| `desviacion` | DV-xx | `vigente`, `retirada` |
| `corrida` | run_id | `ok`, `interrupted`, `failed` |

Los tipos, formatos de ID, estados y relaciones válidos están en `context/validar_kg.py`, que los
revisa en cada commit (hook `validar-kg`, D-23). Si se agrega uno, se cambia allí y en esta tabla.

**Arista:** `{"de", "rel", "a"}` con `rel` en:

| Relación | Significado |
|---|---|
| `pertenece_a` | tarea o ADR → etapa |
| `se_analiza_en` | decisión abierta → etapa |
| `depende_de` | decisión → decisión que debe cerrarse antes |
| `afecta` | decisión → supuesto, tarea o decisión que cambia |
| `respalda` | evidencia → decisión, ADR o supuesto |
| `reemplaza` | decisión nueva → decisión anterior |
| `implementa` | tarea → decisión |
| `documenta` | ADR → decisión |
| `cierra` | decisión tomada (D-xx) → decisión abierta (A-xx) que resuelve |

### Consultas útiles

```bash
# Decisiones abiertas
jq -r '.nodos[] | select(.tipo=="decision" and .estado=="abierta") | "\(.id)  \(.titulo)"' context/kg.json

# Qué hay en una etapa (tareas y decisiones)
jq -r --arg e E1 '.aristas[] | select(.a==$e) | "\(.de) \(.rel)"' context/kg.json

# De qué depende una decisión y a qué afecta
jq -r --arg id A-06 '.aristas[] | select(.de==$id) | "\(.rel) \(.a)"' context/kg.json

# Dónde leer un nodo (luego: grep -n "<buscar>" <ruta>)
jq -r --arg id T-13 '.nodos[] | select(.id==$id) | "\(.ruta)  \(.buscar)"' context/kg.json

# Supuestos sin verificar
jq -r '.nodos[] | select(.tipo=="supuesto" and .estado=="por_verificar") | "\(.id)  \(.titulo)"' context/kg.json
```

### Reglas de mantenimiento

- Se actualiza **en el mismo commit** que el cambio que describe (decisión nueva, tarea cerrada, ADR,
  supuesto verificado) y se revisa en cada `/cerrar`.
- Nunca se borra un nodo de decisión: se cambia su estado y se agrega la arista `reemplaza`.
- Toda arista apunta a IDs existentes. Pre-commit valida la sintaxis (`check-json`) y el contenido
  (`validar-kg`); a mano: `python3 context/validar_kg.py`.
