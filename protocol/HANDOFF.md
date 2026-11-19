# Handoff — EDGE-DB

> **Es lo único que se lee al retomar** (`/retomar`). Se reescribe al cerrar cada sesión (`/cerrar`): solo
> lo vigente. Lo resuelto pasa a `HISTORIAL.md`.
> Última actualización: 2026-11-16 (arranque del repositorio; se descarta implementar con Fable).
>
> **Modo de trabajo:** paso a paso, con explicación y auditoría del alumno antes de avanzar
> (`CLAUDE.md` §Trabajo paso a paso). Nunca encadenar varias tareas sin su revisión.

## 1. Estado

- Repositorio `The-Tito/EDGE-DB` (privado): `main` con la estructura inicial y `develop` creada desde ahí.
  Sin PR abiertos. A partir de ahora todo entra por `feature/T-xx-…` → PR a `develop`.
- **T-01 en curso:** hechos la estructura, `CLAUDE.md`, `.claude/`, `ia/` y `protocol/` (playbook,
  análisis, plan, bitácora, evidencia del profesor). Falta pre-commit.
- Hardware: Raspberry A (con disipador) **no disponible aún**; microSD ADATA 32 GB A1 ya comprada.
  Raspberry B: sin información.

## 2. Siguiente tarea: cerrar T-01 y hacer T-02 (protocolo)

**Rama:** `feature/T-01-pre-commit`, luego `feature/T-02-protocolo`.

**Pasos sugeridos (uno a la vez, con revisión):** (1) qué es pre-commit y qué revisa cada hook;
(2) instalar herramientas y escribir la configuración; (3) probarla con un secreto falso para ver que
gitleaks lo bloquea; (4) T-02: un ADR de ejemplo revisado por el alumno antes de escribir los demás.

**T-01 (resto):** `.pre-commit-config.yaml` con `pre-commit-hooks`, `gitleaks` (llaves SSH de la Pi),
`ruff` (check + format) y `shellcheck`. Versiones fijas y verificadas (al menos dos semanas de
publicadas). Instalar `pre-commit` y `shellcheck` con `brew` si no están.

**T-02:** `protocol/supuestos.md`, `protocol/decisiones/ADR-001…` (D-01 a D-08 del plan),
`protocol/desviaciones.md` y `protocol/equivalencias-orders.md`.

**Qué leer, solo esto:**

| Tema | Comando |
|---|---|
| Criterios de T-01 y T-02 | `grep -n "### T-0[12]" -A 12 protocol/plan-implementacion.md` |
| Decisiones D-01 a D-08 | `sed -n '/## 0. Decisiones/,/## 1. Estructura/p' protocol/plan-implementacion.md` |
| Supuestos S1–S10 | `sed -n '/## 4. Supuestos/,/## 5. Riesgos/p' protocol/analisis-inicial.md` |
| Esquema de `visitas` y equivalencias Q1/Q2 con `orders` | Antecedente: `grep -n "^## " "../Anterior experimento/Experimento/experimento/docs/decisiones.md"`; leer §1 y §8 por rango |

**Decisiones pendientes (preguntar antes de escribir los ADR):**
1. Si D-01 a D-08 van como un ADR cada una o agrupadas (recomendación: una por ADR, cortas).
2. Cómo se nombra la variante de Q1/Q2 si en Pi se cambia el periodo o K de Q2 (se decide tras el piloto;
   por ahora, solo dejarlo anotado en `desviaciones.md`).

**Criterios de cierre:** los del plan para T-01 y T-02; cada supuesto con estado y forma de verificarse.

## 3. Después (en orden)

1. **T-05** Factibilidad previa de MongoDB con QEMU (`-cpu cortex-a53`) y la Pi simulada: define qué
   versión de MongoDB llevar preparada y condiciona T-07.
2. **T-06** Generador del dataset (preguntar cómo formar los subconjuntos).
3. **T-07** Cargas de trabajo y verificación de equivalencia.

## 4. Cómo levantar el entorno

Aún no hay entorno. Herramientas en la Mac: Docker Desktop, Python 3.13, Tectonic.

## 5. Reglas y trampas vigentes

- Las reglas del experimento están en `CLAUDE.md`; las más fáciles de romper: no copiar archivos del
  antecedente, no reportar cifras de Docker/QEMU, CSV con las 35 columnas exactas, sin `Co-Authored-By`.
- `qemu-aarch64` en modo usuario no existe en macOS: usar un contenedor Linux ARM64 con `qemu-user`.
- El antecedente está **fuera del repo** (`../Anterior experimento/`) y no se versiona aquí.
- La foto de la microSD que mandó el alumno incluye el ticket de pago: **no se sube**. Para `hardware/`
  pedir una foto solo del empaque.

## 6. Deuda abierta

- Número de modelo de la microSD (reverso del empaque).
- Disponibilidad de medidor USB de energía, fuente y cable (S5, S6).
- Si existe una Raspberry B y si los disipadores son intercambiables (S3, S4).
