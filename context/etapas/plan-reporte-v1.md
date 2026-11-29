# Plan local del reporte V1 de EDGE-DB

## Objetivo y alcance acordados

**Pregunta central.** ¿Qué cargas JSON puede sostener Raspberry A con MongoDB y PostgreSQL JSONB, y qué limita su rendimiento y estabilidad cuando aumentan el volumen de datos y la concurrencia?

**Enfoque.** Caracterizar el equipo de borde y sus límites. Usar las comparaciones entre motores dentro de cada condición para explicar el costo de escalar en latencia, rendimiento, CPU, RAM y E/S. La matriz principal responde la pregunta central. Los ensayos de capacidad y OOM amplían el alcance como anexos con sus propias condiciones y criterios de interpretación.

**Unidad física.** Describir Raspberry A a través del inventario del montaje ensayado. Incorporar modelo, revisión, CPU, RAM física y utilizable, carcasa disipadora, microSD, versión de DietPi, kernel, estado de swap, alimentación y Ethernet USB desde la Mac. Usar el inventario registrado como fuente de las cifras del informe.

**Formato.** Entregar fuente editable en LaTeX y PDF compilado en `report/`. La primera versión se prepara para revisión del alumno. El playbook rige la cobertura de entregables y las indicaciones del profesor están registradas en `protocol/README.md`. T-12 aporta el procedimiento de reproducción del montaje y del análisis.

## Índice y evidencia por sección

| Sección | Contenido y comprobación |
|---|---|
| **1. Resumen y objetivo** | Plantear la pregunta central, especificar qué montaje y cargas se estudiaron y adelantar el hallazgo principal. Revisar al final para que coincida con las cifras y el alcance de las conclusiones. |
| **2. Inventario y montaje** | Basarse en `hardware/edge-a.json`, `hardware/inventario.md`, las fotos y `telemetry/conexion.md`. Separar RAM nominal de RAM utilizable y capacidad nominal de la microSD de la detectada. Explicar la función de la Mac y de la Pi. |
| **3. Selección del sistema operativo y línea base** | Comparar tres arranques por distribución en reposo. Mostrar memoria disponible, CPU de reposo y tiempo de arranque donde la evidencia sea comparable. Explicar la elección de DietPi y que parte de la diferencia de memoria coincide con distinta RAM visible al kernel. Documentar los temporizadores pausados en Ubuntu y que el ensayo de cargas se hizo en DietPi. Distinguir la selección inicial de la línea base posterior, ya con swap desactivado. Fuentes en `protocol/sistema-operativo.md`, ADR-005 y `telemetry/fase0.md`. |
| **4. Método y factibilidad** | Explicar MongoDB comunitario 7.0.40 y PostgreSQL 17.12, instalación secuencial, configuración, pruebas funcionales y persistencia. Resumir el corpus sintético, semilla, prefijos, verificación por hash y equivalencia de Q1 y Q2. Explicar cómo el piloto fijó condiciones, ventanas, concurrencia, criterios de parada, checkpoints y cadencia de muestreo. Fuentes en `protocol/factibilidad.md`, `protocol/equivalencias-orders.md`, ADR-010 y `runner/final.yaml`. |
| **5. Análisis exploratorio** | Mostrar cobertura de la matriz, resultados validados, distribución de latencias y registro de interrupciones. Comprobar IDs, condiciones, campos incompletos y recuentos que sustentan P99. Mantener trazabilidad de entorno de prueba, piloto, recuperación y anexos. |
| **6. Análisis descriptivo** | Presentar mediana, IQR y número de corridas válidas, fallidas e interrumpidas por condición. Graficar P95 y P99 frente al volumen con un cliente y rendimiento frente a concurrencia con 50 000 visitas. Mostrar CPU, RSS, `MemAvailable`, E/S y evolución temporal de temperatura y frecuencia. |
| **7. Análisis diagnóstico** | Relacionar patrones de escalamiento con CPU, memoria y planes de ejecución. En Q1 revisar la coincidencia entre escrituras de la microSD y planes con temporales. Identificar qué afirmaciones son mediciones directas y cuáles quedan como hipótesis. Indicar temperatura ambiente sin medición y energía excluida según DV-02. |
| **8. Conclusiones y recomendaciones operativas** | Responder qué sostuvo la Pi, qué costó aumentar la carga y cuáles límites se observaron. Para cada conclusión indicar consulta, motor, volumen, concurrencia y evidencia. Recomendar configuraciones en función de la carga y del objetivo de latencia. |
| **9. Reproducción y uso de IA** | Dar los comandos para regenerar tablas, figuras y PDF. Enlazar la guía de montaje y recuperación de T-12, el registro de modelos y prompts y la auditoría de afirmaciones. |
| **Anexos** | Capacidad por volumen y concurrencia, carga combinada, OOM sintético y eventos OOM observados en ambos motores. Citar configuraciones, ventanas, contadores, PID, arranque y registro del kernel cuando correspondan. |

## Análisis y figuras que faltan por cerrar

- **Exploratorio.** Auditar los estados de los intentos y generar una gráfica de distribución de latencias desde los archivos de cada cliente. Identificar el número de consultas y de repeticiones que respalda la gráfica. Cuando se combinen consultas de varias corridas, indicar si el gráfico agrega observaciones o resume repeticiones.
- **Descriptivo.** Reutilizar `runner/consolidar.py`. El consolidado ya se regenera desde la matriz y se verificaron 80 corridas válidas, 16 celdas con cinco repeticiones y los 35 campos exactos del playbook. Generar tablas LaTeX desde el consolidado sin transcribir cifras. Mostrar IQR y conteos aunque algunos grupos tengan cero fallos. Para series térmicas, dar la regla de selección de trazas, sus `run_id` y la ventana de cada consulta.
- **Diagnóstico.** Comparar solo condiciones comunes al atribuir una diferencia a la consulta o a la concurrencia. La CPU cercana a su capacidad es compatible con la degradación observada. Los contadores de microSD incluyen la actividad del dispositivo completo. El RSS agregado incluye páginas compartidas y `MemAvailable` corresponde a todo el sistema. Las pruebas del SO establecen diferencias en reposo. La matriz se ejecutó bajo carga con DietPi.
- **Trazabilidad cuantitativa.** Generar las cifras de tablas, figuras y párrafos de resultados desde los archivos fuente. Dejar en la auditoría un enlace o comando de comprobación para cada afirmación importante. Verificar unidades y redondeos. Conservar extremos e incidencias con su causa cuando se conozca.
- **Criterio de energía.** Mantener vacíos los campos de energía y explicar DV-02. Las medidas térmicas se refieren al SoC del montaje inventariado.

## Conclusiones de trabajo que debe sostener la V1

1. Ambos motores completaron las cargas formales de Raspberry A hasta 50 000 visitas y cinco clientes, dentro de las combinaciones y ventanas configuradas.
2. En la matriz, aumentar clientes a volumen fijo elevó tanto el rendimiento como el P95. PostgreSQL mostró una diferencia clara en Q2 a 50 000 visitas con cinco clientes. Q1 mostró P95 cercanos entre motores en esa condición y escrituras distintas en la microSD.
3. Comparar sistemas operativos en reposo justificó elegir DietPi por el margen de RAM. Las diferencias de latencia entre los motores corresponden a una configuración común en DietPi.
4. Los ensayos extra documentaron límites de latencia, plazo y memoria bajo condiciones específicas. En PostgreSQL el OOM ocurrió durante el escalón de dos clientes con `work_mem = 64 MB`. En MongoDB el OOM de `mongod` quedó confirmado tras recuperar SSH en el mismo arranque, después de la ventana interrumpida. La causa del bloqueo inicial permanece abierta.
5. El OOM sintético caracteriza la carga que retuvo bloques de memoria. Su intervalo pertenece a esa prueba, con la Pi en reposo y sin swap.

## Orden de trabajo para retomar

1. Trabajar desde un checkout actualizado de `origin/develop` en una rama de T-11. Preservar los cambios locales del checkout principal. La base de evidencia revisada incluye el PR 82.
2. Regenerar el consolidado. Compararlo con el JSON versionado. Revisar la matriz, los metadatos y los anexos antes de generar las tablas.
3. Completar `report/generar.py`, las figuras y `report/main.tex`. Redactar primero método y descriptivo. Escribir diagnóstico, conclusiones y resumen cuando estén cerradas las referencias.
4. Compilar con Tectonic. Renderizar todas las páginas y comprobar portada, tablas, títulos, paginación, figuras, signos, enlaces y anexos. Extraer texto del PDF para verificar que las unidades y referencias se leen correctamente.
5. Aplicar la lista de verificación de `.claude/agents/auditor-reporte.md`. Registrar el uso de IA con la guía local. Entregar la V1 para revisión del alumno, incorporar sus observaciones y completar la guía T-12 y el índice final del repositorio.

Comandos de referencia desde la raíz de un checkout actualizado.

```sh
python -m runner.consolidar results/raw/matriz/edge-a-20261127-v2 > /tmp/edge-db-consolidado-verificado.json
cmp /tmp/edge-db-consolidado-verificado.json results/processed/edge-a-20261127-v2.json
python -m runner.graficar /tmp/edge-db-consolidado-verificado.json /tmp/edge-db-figuras-verificadas
python -m report.generar
(cd report && tectonic --keep-logs main.tex)
```

Los dos últimos comandos forman parte del cierre de T-11. Usar un entorno con las dependencias de `runner/requirements.txt` y `runner/requirements-figuras.txt`.

## Punto de reanudación

- La V1 está en la copia de trabajo local `EDGE-DB-reporte-v1`, al lado de `EDGE-DB`, en la rama `feature/T-11-reporte-v1`. Los archivos principales son `report/main.tex`, `report/main.pdf` y `report/generar.py`.
- Se corrigió la compilación. Se generaron las tablas, la distribución acumulada de latencia, las curvas de escalamiento y las series de temperatura y frecuencia. Se comprobaron las siete páginas del PDF y se registró el cotejo técnico en `ia/auditorias/reporte-v1.md`.
- La revisión del alumno y el cierre de T-12 quedan pendientes.

## Criterio de cierre

El PDF se recompila desde una rama limpia con los datos trazables. El índice y las conclusiones respaldan la pregunta central. La comparación del SO, los tres niveles de análisis y los anexos tienen evidencia reproducible. La auditoría queda registrada y la guía de ejecución permite reproducir el montaje y el análisis.
