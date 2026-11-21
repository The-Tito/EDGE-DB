# EDGE-DB · Bases de datos JSON en computación de borde

Caracterización de **MongoDB** y **PostgreSQL JSONB** en una **Raspberry Pi Zero 2 W** (4 × Cortex-A53 a
1 GHz, 512 MB de RAM, microSD): rendimiento, estabilidad, huella de recursos y condición térmica.
Práctica de Bases de Datos en la Nube (IT2iD, Universidad Politécnica de Chiapas, 2026).

## Preguntas de investigación (playbook §1)

- **M1** ¿Qué tamaños de dataset y cargas JSON ejecuta cada motor de forma estable?
- **M2** ¿Cómo cambian latencia P95/P99 y throughput con el volumen y la concurrencia?
- **M3** ¿Qué relación hay entre CPU, memoria, I/O de microSD, fallos y desempeño?
- **M4** ¿La disipación modifica temperatura, frecuencia, throttling y rendimiento?
- **M5** ¿Cuál es el consumo energético por ejecución y por cada 1,000 documentos (si se mide)?

## Estructura

Sigue el playbook §13, más cuatro carpetas de apoyo (`context/`, `ia/`, `provision/`, `simulator/`).

| Carpeta | Contenido |
|---|---|
| `protocol/` | Playbook, supuestos, decisiones (ADR), desviaciones, runbook, bitácora |
| `context/` | Memoria de trabajo: plan, análisis inicial, análisis por etapa, registro de decisiones y grafo de conocimiento (`kg.json`) |
| `ia/` | Modelos de IA usados, registro de prompts y auditorías del texto asistido |
| `.claude/` | Comandos, agentes y skills con que se trabajó (parte del proceso documentado) |
| `hardware/` | Inventario de las tarjetas, microSD, alimentación y fotografías |
| `provision/` | Preparación de la Pi e instalación, desinstalación y verificación de cada motor |
| `simulator/` | Pi simulada en Docker y pruebas de factibilidad con QEMU (no producen resultados) |
| `dataset/` | Generador, manifiestos y hashes (los datos se regeneran con la semilla) |
| `workloads/` | Q1 y Q2 en MongoDB y SQL, esquemas, índices y verificación de equivalencia |
| `runner/` | Orquestador externo, configuración, validación y consolidación |
| `telemetry/` | Muestreador de la Pi, red y reloj, energía |
| `results/` | `raw/`, `processed/`, `figures/`; `entorno_prueba/` para ensayos que **no** son resultados |
| `report/` | Reporte en LaTeX y PDF |

## Estado

En construcción. El avance se registra en [`protocol/bitacora.md`](protocol/bitacora.md) y el plan en
[`context/plan-implementacion.md`](context/plan-implementacion.md).
