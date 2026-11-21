# Etapa 0 · Base del repositorio — análisis y plan

> Estado: **cerrada el 2026-11-21** con la confirmación del alumno. Análisis aprobado el mismo día (D-18), decisiones D-20 a D-28.
> Pasos en `context/plan-implementacion.md` (`sed -n '/### Etapa 0/,/### Etapa 1/p'`). Tareas: T-01 (resto)
> y T-02. Decisión abierta que toca: **A-01**.

## Objetivo

Dejar el repositorio **seguro y con las reglas del experimento formalizadas antes de tocar la Pi**: que
ningún secreto (llaves SSH, contraseñas del Wi-Fi o de los motores) pueda llegar a GitHub, que las
decisiones de diseño tengan su ADR y que los supuestos tengan una forma de verificarse. Lo que se mida
desde la etapa 1 se apoya en estas reglas (por ejemplo, ADR «cifras de ensayo no se reportan»).

## Situación actual

- Hecho de T-01: estructura, `.gitignore` (secretos, `.venv/`, `dataset/data/`), `CLAUDE.md`, `.claude/`,
  `ia/`, `context/`. Falta pre-commit.
- `protocol/decisiones/` vacía. Existen D-01 a D-08 solo como tabla (`context/decisiones.md`).
- Aún no hay código (`.py` o `.sh`) ni archivos con espacios al final; el archivo más grande es el
  playbook (185 KB).
- `simulator/` solo tiene su README; no se ha escrito nada de la Pi simulada ni de QEMU.

## Análisis por paso

### 0.1 · pre-commit (T-01)

**Problema:** un secreto que llega a un commit queda en el historial aunque se borre después; si llega a
GitHub hay que rotarlo. La revisión tiene que ocurrir **antes** del commit, en la Mac.

| Opción | Ventaja | Desventaja |
|---|---|---|
| **Framework `pre-commit`** (recomendada) | Configuración versionada (`.pre-commit-config.yaml`), versiones fijas, cada hook en su propio entorno | Hay que instalarlo una vez (`brew install pre-commit`) |
| Hooks de git escritos a mano (`.git/hooks/`) | Sin dependencias | No se versionan ni se fijan versiones; difícil de mantener |
| Solo CI en GitHub Actions | Revisa también los PR | Llega tarde: el secreto ya está en el remoto |

**Hooks propuestos:**
- `pre-commit-hooks`: `detect-private-key`, `check-added-large-files` (evita subir datos o CSV pesados),
  `check-json` (valida `context/kg.json`), `check-yaml`, `check-merge-conflict`, `end-of-file-fixer` y
  `trailing-whitespace` (con `--markdown-linebreak-ext=md`).
- `gitleaks`: llaves, tokens y contraseñas por patrón.
- `ruff` (check + format): Python del generador, runner y análisis (aún no hay, queda listo).
- `shellcheck`: scripts de aprovisionamiento y medición en la Pi.
- **Hook local `validar-kg`** (pequeño script de Python): que toda arista apunte a IDs existentes, que no
  se repitan IDs y que los estados sean válidos. `check-json` solo revisa la sintaxis.

Versiones fijas, con al menos dos semanas de publicadas, verificadas en el paso. **Verificación:** un commit
con una llave falsa es rechazado por gitleaks/`detect-private-key`; `pre-commit run --all-files` pasa limpio.

### 0.2 · ADR esenciales y A-01 (T-02)

**Formato ADR** (corto): estado · fecha · contexto · opciones consideradas · decisión · consecuencias ·
relacionado (D-xx, A-xx, S-xx, §playbook).

**Qué merece ADR:** las decisiones de diseño del experimento que se defienden en el reporte. Las de
proceso (D-09 a D-19) se quedan solo en `context/decisiones.md`. Propuesta de agrupación:

| ADR | Tema | Decisiones | Por qué ahora |
|---|---|---|---|
| ADR-001 | Dataset: esquema lógico de `visitas`, datos regenerados | D-01, D-02 | Es la mayor diferencia con el playbook |
| ADR-002 | Arquitectura de ejecución: un motor a la vez, nativo, carga y telemetría desde la Mac | D-05, D-06 | Condiciona el SO y el aprovisionamiento (etapas 1 y 3) |
| ADR-003 | Integridad de resultados: cifras de Docker/QEMU no se reportan, código propio | D-07, D-03 | Debe existir antes de la primera medición (1.3) |
| ADR-004 | Retiro de la Pi simulada y QEMU | A-01 | Decide si T-05 sigue en el plan |

D-04 (Q1/Q2) se escribe en la etapa 4 y D-08 (reporte) en la etapa 6, cuando se implementan.

**A-01, análisis previo** (el detallado va en ADR-004):

| Opción | Valor con la Pi en mano | Costo / riesgo |
|---|---|---|
| **a) Retirar T-05 completa** (recomendada) | La factibilidad de MongoDB se prueba en el hardware real: descargar el binario y correr `mongod --version` en la Pi no requiere regrabar la microSD | Si la Pi falla, no hay entorno alterno (se revive desde el ADR) |
| b) Conservar solo QEMU | Probar builds sin la Pi | QEMU no reproduce memoria, I/O ni temperatura; duplica lo que la Pi responde con certeza |
| c) Conservar ambas | Desarrollar el runner sin la Pi | Tiempo de construcción alto y riesgo de mezclar cifras de prueba |

Consecuencias de (a): `simulator/` se elimina, T-05 queda `descartada` en el plan y el grafo,
`results/entorno_prueba/` se conserva por si alguna prueba local se etiqueta así. No es una desviación del
playbook (el simulador era agregado nuestro).

### 0.3 · Supuestos y desviaciones (T-02)

- `protocol/supuestos.md`: S1–S10 con **estado, cómo se verifica, en qué etapa y evidencia**. Se toma de
  `context/analisis-inicial.md` §4 y se actualiza (S7 ya resuelto por D-01; S3 falso por diseño).
- `protocol/desviaciones.md`: formato DV-xx (qué dice el playbook · qué hacemos · motivo · impacto ·
  ADR). Ya hay una conocida: **DV-01, dataset `visitas` en lugar de `orders`** (ADR-001).
- `protocol/equivalencias-orders.md` (pedido en T-02): equivale campo a campo y consulta a consulta;
  necesita el esquema y las consultas definidas, que son de la etapa 4.

## Riesgos de la etapa

- **Texto de ADR generado por IA sin auditar** (causal de invalidación): cada ADR lo revisa el alumno
  antes del commit; se empieza por uno de ejemplo.
- **Falsos positivos de gitleaks** (por ejemplo, el patrón `id_*` del `.gitignore`): se ajusta con una
  lista permitida mínima y justificada, nunca desactivando el hook.
- **Que la etapa 0 retrase la Pi:** es trabajo de una sesión; el paso 1.0 (material) se revisa en paralelo.

## Plan breve

| # | Paso | Rama | Commits (uno por implementación) |
|---|---|---|---|
| 1 | Aprobar este análisis | `feature/T-01-etapa-0` | `docs(context)`: este archivo + grafo |
| 2 | 0.1 pre-commit | `feature/T-01-pre-commit` | `chore`: configuración · `feat`: `validar-kg` · `docs`: bitácora/grafo |
| 3 | 0.2 ADR-001 de ejemplo → revisión → ADR-002 a 004 | `feature/T-02-adr` | un `docs(protocol)` por ADR · `refactor`: retiro de `simulator/` si A-01 = a |
| 4 | 0.3 supuestos y desviaciones | `feature/T-02-supuestos` | `docs(protocol)`: supuestos · desviaciones |
| 5 | Cierre de etapa: «Para defender», registro de IA, grafo | en la última rama | `docs` |

## Decisiones del alumno (2026-11-21)

| ID | Decisión |
|---|---|
| D-20 | Framework `pre-commit` (descartados: hooks de git a mano y solo CI) |
| D-21 | Cuatro ADR agrupados por tema (tabla de 0.2); D-04 en la etapa 4 y D-08 en la etapa 6 |
| D-22 | `protocol/equivalencias-orders.md` se escribe en la etapa 4; T-02 se cierra sin él |
| D-23 | Hook local `validar-kg` en 0.1 |
| D-24 | `shellcheck` como hook `shellcheck-py`, con versión fija y sin `brew` |

Sigue abierta **A-01**, con recomendación preliminar (a) retirar; se decide al revisar ADR-004.

## Criterios de cierre de la etapa

- [x] `pre-commit` instalado; una llave falsa queda bloqueada; `pre-commit run --all-files` pasa limpio.
- [x] ADR-001 a ADR-004 revisados y aprobados por el alumno; A-01 cerrada con D-28.
- [x] `protocol/supuestos.md` con S1–S10 (estado y forma de verificarse) y `protocol/desviaciones.md`
      con su formato y DV-01.
- [x] `context/kg.json` y `context/decisiones.md` al día (nodos ADR, T-01 y T-02 cerradas).
- [x] Bitácora con la confirmación del alumno y 2 o 3 preguntas «Para defender»; registro de IA.
