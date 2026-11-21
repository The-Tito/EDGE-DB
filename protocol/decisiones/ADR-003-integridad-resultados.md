# ADR-003 · Integridad de resultados: solo cuenta lo medido en la Pi y el código es propio

- **Estado:** aceptado (revisado y aprobado por el alumno el 2026-11-21)
- **Fecha:** 2026-11-21 (decisiones tomadas con el plan el 2026-11-16)
- **Decisiones:** D-07, D-03, D-27 · **Reglas relacionadas:** `CLAUDE.md` §Reglas del experimento 1 a 5
- **Instrucciones del profesor:** `protocol/README.md` §Fuentes, puntos 2 y 3

## Contexto

Las instrucciones del profesor invalidan la entrega si hay **resultados falsos**, **código clonado** o
**copias de archivos entre entregas**. Dos situaciones del proyecto crean ese riesgo sin mala intención:

1. **Cifras de ensayo.** Durante el desarrollo se puede probar en la Mac (Docker, QEMU, PostgreSQL local)
   para depurar el runner o una consulta. Esas cifras salen de otro hardware; si llegaran a una tabla del
   reporte, serían resultados falsos aunque se hayan medido de verdad.
2. **El antecedente.** El experimento anterior del alumno ya tiene generador, consultas y runner. Copiarlos
   o adaptarlos es la forma más rápida de avanzar y es justo lo que invalida la entrega.

## Opciones consideradas

**Sobre las cifras de ensayo**

| Opción | A favor | En contra |
|---|---|---|
| **A. Separación física y etiqueta**: solo lo medido en la Pi va a `results/raw/`; lo demás a `results/entorno_prueba/` | Imposible confundirlas al generar el reporte; las pruebas quedan como evidencia del desarrollo | Disciplina al guardar cada prueba |
| B. Citar cifras de ensayo en el reporte «como referencia» | Más contexto en el análisis | El lector no distingue qué es medición real; contradice la regla de resultados falsos |
| C. No guardar las pruebas | Nada que confundir | Se pierde la evidencia de cómo se depuró el método |

**Sobre el código**

| Opción | A favor | En contra |
|---|---|---|
| **A. Reescribir todo para este contexto**; del antecedente se reutiliza el conocimiento, citado | Sin riesgo de copia; el código responde a la Pi (sin Docker ni cgroups, CSV de 35 columnas) | Más trabajo |
| B. Adaptar los archivos del antecedente | Rápido | Es la causal de invalidación «copias de archivos entre entregas»; arrastra supuestos de Docker |

## Decisión

**Opción A en ambos casos.**

- **Ninguna cifra obtenida en Docker, QEMU o la Mac es un resultado.** Se guarda en
  `results/entorno_prueba/` y, si se menciona, se etiqueta como «prueba del entorno». El reporte genera sus
  tablas y figuras **solo** desde `results/raw/` y `results/processed/` (cero números a mano).
- **Todo el código se escribe para este repositorio.** Del antecedente se reutiliza el conocimiento (las
  trampas de método, como la de `estudios[]` polimórfico en ADR-001) y se cita su origen
  (`docs/decisiones.md` §n del antecedente), nunca se copian archivos.

## Consecuencias

- Cada corrida guarda en `results/raw/<run_id>/meta.json` el `hostname`, la arquitectura y el modelo de la
  tarjeta. El runner (T-09) **rechaza** consolidar una corrida cuyo origen no sea la Raspberry.
- Las corridas fallidas o con valores extremos no se borran: se reportan con su causa
  (`interrupted`/`failed`, `CLAUDE.md` §Reglas 5).
- El texto del reporte pasa por el agente `auditor-reporte`, que contrasta cada afirmación con los datos.
- El antecedente se consulta fuera del repositorio (`../Anterior experimento/`) y no se versiona aquí.
