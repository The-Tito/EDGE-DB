# ADR-004 · Retiro de la Pi simulada y de las pruebas con QEMU

- **Estado:** aceptado (decisión del alumno el 2026-11-21)
- **Fecha:** 2026-11-21
- **Decisiones:** A-01 (cerrada), D-28 · **Tarea afectada:** T-05 · **Relacionado:** ADR-002, ADR-003, D-12

## Contexto

El plan del 2026-11-16 se escribió **sin la Raspberry**. Para no esperarla se planeó T-05:

- una **Pi simulada**: contenedor Debian ARM64 con 512 MB y SSH, para probar el aprovisionamiento, el runner
  y la telemetría como si fuera la tarjeta;
- pruebas con **QEMU** emulando el Cortex-A53 (ARMv8.0) para saber, antes de tener hardware, qué versiones de
  MongoDB arrancan y cuáles fallan con *Illegal instruction*.

Desde el 2026-11-19 la Raspberry A está disponible. Hasta hoy no se ha construido nada de T-05
(`simulator/` solo tiene su README).

## Opciones consideradas

| Opción | Valor con la Pi en mano | Costo / riesgo |
|---|---|---|
| **a) Retirar T-05 completa** | La factibilidad de MongoDB se prueba en el hardware real, que es la respuesta definitiva: descargar el binario y correr `mongod --version` en la Pi no exige regrabar la microSD | Si la Pi se daña, no hay un entorno alterno listo (se puede retomar desde este ADR) |
| b) Conservar solo QEMU | Probar binarios de MongoDB sin la Pi | QEMU no reproduce memoria, I/O de la microSD ni temperatura; responde con menos certeza lo mismo que la Pi |
| c) Conservar ambas | Desarrollar el runner sin ocupar la Pi | Construir y mantener el contenedor cuesta tiempo; aumenta la cantidad de cifras de ensayo que hay que mantener separadas (ADR-003) |

**Criterios:** certeza de la respuesta, tiempo de construcción, riesgo de mezclar cifras de prueba con
resultados y si ayuda a aprender el experimento en su hardware real.

## Decisión

**Opción (a): retirar T-05 completa** (decisión del alumno, D-28, que cierra A-01). Con la tarjeta
disponible, el simulador responde peor y más tarde preguntas que la Pi responde con certeza. El runner y la
telemetría se desarrollan directamente contra la tarjeta.

## Consecuencias

- Se elimina `simulator/`; T-05 queda `descartada` en el plan y en el grafo; A-01 pasa a `cerrada` con un
  D-xx que la resuelve.
- Se actualizan `README.md`, `context/plan-implementacion.md` §1 (estructura) y `CLAUDE.md` §Entorno (la
  nota sobre `qemu-aarch64` deja de aplicar).
- `results/entorno_prueba/` **se conserva** para cualquier prueba local que deba etiquetarse (ADR-003).
- No es una desviación del playbook: el simulador era un agregado de este plan, no un requisito.
- Si la Pi deja de estar disponible, este ADR se reemplaza por uno nuevo que reactive la opción (b) o (c).
