# EDGE-DB · Bases de datos JSON en el borde

**MongoDB y PostgreSQL JSONB en una Raspberry Pi Zero 2 W de 512 MB.** Mide rendimiento, uso de
recursos, estabilidad y comportamiento térmico con el mismo corpus y las mismas consultas, en hardware
físico y con un solo motor activo a la vez.

📄 **[Reporte (PDF)](report/main.pdf)** · [Fuente LaTeX](report/main.tex) ·
[Mapa de evidencia](report/README.md) · [Bitácora](protocol/bitacora.md)

Práctica de *Bases de Datos en la Nube*, Ingeniería en Tecnologías de la Información e Innovación
Digital (IT2iD), Universidad Politécnica de Chiapas, 2026.

---

## Pregunta

En un nodo de borde, la base de datos comparte CPU y memoria con el sistema operativo y depende de una
microSD. ¿Qué cargas JSON puede sostener cada motor y qué limita su rendimiento y su estabilidad al
crecer el volumen o la concurrencia? Las preguntas M1 a M5 vienen del
[playbook](protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf):

| | Pregunta | Cómo se responde |
|---|---|---|
| M1 | Cargas viables | Matriz formal y ensayos de capacidad hasta 400 000 visitas |
| M2 | Latencia y rendimiento | P95, P99 y consultas/s por volumen y concurrencia |
| M3 | Recursos y fallos | CPU, RAM, E/S de la microSD, planes de ejecución y eventos de OOM |
| M4 | Disipación | Temperatura, frecuencia e indicadores de firmware de la placa con carcasa disipadora |
| M5 | Energía | Excluida: sin medidor eléctrico no se estima ([DV-02](protocol/desviaciones.md)) |

## Resultados principales

Medianas de la matriz formal con 50 000 visitas y cinco clientes. El reporte las presenta con su IQR y
sus corridas válidas.

| Indicador | MongoDB 7.0 | PostgreSQL 17 JSONB |
|---|---:|---:|
| Q2 · consultas/s | 14,74 | 39,37 |
| Q2 · latencia P95 | 427,27 ms | 177,54 ms |
| Q1 · latencia P95 | 3 497,88 ms | 3 473,45 ms |
| Q1 · escrituras en la microSD por ventana | 4,33 MB | 4 086,37 MB |
| Ocupación con 50 000 visitas (datos e índices) | 6,35 MB | 45,35 MB |
| Mayor volumen con corridas válidas de Q2 (un cliente, plazo de 5 s) | 400 000 | 100 000 |

- **Los dos motores son viables** en las 16 celdas de la matriz: 80 corridas válidas, cinco por celda.
  Ninguna corrida registró limitación térmica ni subvoltaje.
- **La latencia sola no basta para comparar.** En Q1 los P95 casi coinciden, pero PostgreSQL escribió
  casi mil veces más en la microSD con cinco clientes, y no con uno o dos. La causa probable son los
  archivos temporales de su ordenamiento externo; es una hipótesis declarada, no verificada.
- **Capacidad y velocidad no van juntas.** PostgreSQL responde Q2 más rápido, pero desde 125 000
  visitas sus consultas superan el plazo de 5 s. MongoDB sigue dando respuestas válidas con 400 000.
- **Memoria.** Con 64 MB de `work_mem` y dos agregaciones concurrentes, se registró un OOM global del
  sistema con PostgreSQL. Las fallas se registraron con su secuencia del kernel.

Las 80 corridas, con las 35 columnas del playbook, están en un solo CSV:
[`results/processed/edge-a-20261127-v2.csv`](results/processed/edge-a-20261127-v2.csv).
Las cifras salen de [`report/generados/cifras.tex`](report/generados/cifras.tex), que
[`report/generar.py`](report/generar.py) produce a partir de [`results/`](results/). Ninguna se escribe a
mano en el reporte.

## Diseño experimental

| Elemento | Configuración |
|---|---|
| Placa | Raspberry Pi Zero 2 W Rev 1.0 (4 × Cortex-A53, 512 MB), con carcasa metálica disipadora · [inventario](hardware/inventario.md) |
| Almacenamiento | microSDHC ADATA de 32 GB, A1 |
| Sistema | DietPi 10.9.3 arm64 (Debian 13), elegido midiendo tres distribuciones en reposo · [ADR-005](protocol/decisiones/ADR-005-sistema-operativo.md) |
| Motores | MongoDB 7.0.40 (build comunitaria para ARMv8.0) · PostgreSQL 17.12 de Debian · [ADR-006](protocol/decisiones/ADR-006-mongodb.md), [ADR-007](protocol/decisiones/ADR-007-postgresql.md) |
| Corpus | Visitas médicas sintéticas con el esquema lógico de un experimento previo y semilla fija · [ADR-001](protocol/decisiones/ADR-001-dataset-visitas.md) |
| Consultas | **Q1:** desanida medicamentos, calcula dosis y agrupa por año y fármaco. **Q2:** filtra visitas cerradas y devuelve el ranking de las 1 000 primeras por IMC · [workloads](workloads/) |
| Matriz | 2 motores × {1 000 visitas: Q1, Q2 con 1 cliente; 50 000: Q1, Q2 con 1, 2 y 5 clientes} × 5 repeticiones · [ADR-010](protocol/decisiones/ADR-010-matriz-del-piloto.md) |
| Ejecución | Clientes, validación y almacenamiento en una Mac externa. En la Pi solo corren el motor y un muestreador de costo medido · [ADR-002](protocol/decisiones/ADR-002-arquitectura-ejecucion.md) |

Antes de medir, se verificó que las respuestas de Q1 y Q2 fueran equivalentes entre motores en los cinco
tamaños del corpus (hashes de salida y planes de ejecución,
[validación](results/raw/validacion/dataset-edge-a-20261127/)).

## Reproducir

Con Python 3.13 y [Tectonic](https://tectonic-typesetting.github.io/), las tablas, figuras y el PDF se
regeneran desde los datos crudos, sin la Pi:

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r runner/requirements.txt -r runner/requirements-figuras.txt
.venv/bin/python -m report.generar          # consolida results/ y escribe report/generados/
(cd report && tectonic main.tex)            # compila report/main.pdf
```

Para regenerar el corpus, que no se versiona: `python3 dataset/generador.py`, con la semilla
`20261127`. Los manifiestos y hashes de [`dataset/manifiestos/`](dataset/manifiestos/) permiten
comprobar que es idéntico. Repetir las mediciones requiere la placa: el procedimiento está en
[`provision/`](provision/README.md) y [`runner/`](runner/README.md).

## Estructura

La estructura sigue la sección 13 del playbook, con tres carpetas de apoyo: `context/`, `ia/` y
`provision/`.

| Carpeta | Contenido |
|---|---|
| [`report/`](report/) | Reporte en LaTeX y PDF, generador de cifras y anexos de capacidad y memoria |
| [`results/`](results/) | Datos crudos por corrida (`raw/`), consolidado (`processed/`), figuras y campañas excluidas con su causa |
| [`runner/`](runner/) | Orquestador externo, configuración de la matriz, consolidación y gráficas |
| [`telemetry/`](telemetry/) | Muestreador de la Pi (CPU por núcleo, RAM, E/S, temperatura, frecuencia, firmware) y medición de su costo |
| [`workloads/`](workloads/) | Q1 y Q2 en MongoDB y SQL, índices y verificación de equivalencia |
| [`dataset/`](dataset/) | Generador con semilla, manifiestos y hashes |
| [`provision/`](provision/) | Instalación, verificación y retiro de cada motor en la Pi |
| [`hardware/`](hardware/) | Inventario físico y capturado, fotografías y prueba de la microSD |
| [`protocol/`](protocol/) | Playbook, supuestos, decisiones (ADR), desviaciones y bitácora |
| [`context/`](context/) | Plan, análisis por etapa, registro de decisiones y grafo de conocimiento ([`kg.json`](context/kg.json)) |
| [`ia/`](ia/) | Modelos de IA usados, registro de prompts y auditorías del texto asistido |

## Integridad de los resultados

- **Solo hardware físico.** Ninguna cifra viene de Docker ni de QEMU
  ([ADR-003](protocol/decisiones/ADR-003-integridad-resultados.md),
  [ADR-004](protocol/decisiones/ADR-004-retiro-simulador.md)).
- **CSV con las 35 columnas exactas del playbook (§12.2).** Lo adicional va en `meta.json` por corrida.
- **No se descartan corridas sin causa.** Las fallidas e interrumpidas se reportan; la campaña excluida
  se conserva y se compara con la final en el reporte.
- **Decisiones trazables.** Cada decisión tiene su ID (D-xx, ADR-xxx) en
  [`context/decisiones.md`](context/decisiones.md) y en el grafo, y los commits la citan.
- **Revisiones automáticas.** pre-commit ejecuta gitleaks, ruff, shellcheck y la validación del grafo
  antes de cada commit ([`.pre-commit-config.yaml`](.pre-commit-config.yaml)).

## Uso de IA

El experimento se construyó paso a paso con asistentes de IA. El alumno revisó y aprobó cada paso antes
de avanzar.

- **Asistentes:** Claude Code y Codex. Sus reglas de trabajo están en [`CLAUDE.md`](CLAUDE.md) y
  [`AGENTS.md`](AGENTS.md), y los comandos, agentes y skills, en [`.claude/`](.claude/).
- **Revisión externa:** el alumno hizo con ChatGPT una revisión del reporte.
- **Registro:** los modelos usados y los prompts relevantes están en [`ia/`](ia/), con lo que produjo
  cada uno.
- **Auditorías:** las afirmaciones del reporte se auditaron contra los datos y quedaron en
  [`ia/auditorias/`](ia/auditorias/).

## Limitaciones

Los resultados describen **una sola placa**, con su configuración y con la carcasa disipadora instalada.
No sirven para comparar condiciones térmicas ni para generalizar a otras unidades. No se midió la
temperatura ambiente ni la energía. El reporte declara qué causas quedan como hipótesis y qué evidencia
las confirmaría.

## Cómo citar

Ver [`CITATION.cff`](CITATION.cff). En GitHub, el botón *Cite this repository* genera la referencia.

## Licencia

- **Código:** [MIT](LICENSE).
- **Reporte, documentación y datos:** [CC BY 4.0](LICENSE-docs.md).
- **Material de terceros:** el playbook en `protocol/` es de la Universidad Politécnica de Chiapas y
  conserva sus derechos.

## Autor

Luis Antonio Selvas De León · Universidad Politécnica de Chiapas
