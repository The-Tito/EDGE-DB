# Etapa 4 · Dataset y consultas

> Propuesta del 2026-11-27 para revisión. Tareas T-06 y T-07. Decisiones abiertas A-09 y A-10.
> [Plan de implementación](../plan-implementacion.md#etapa-4--dataset-y-consultas)

## Objetivo

Generar datos sintéticos del esquema `visitas` y cargar el mismo archivo en MongoDB
y PostgreSQL JSONB. Verificar que Q1 y Q2 produzcan el mismo resultado para cada
tamaño evaluado antes de medir rendimiento. El esquema y la equivalencia conceptual
vienen de [ADR-001](../../protocol/decisiones/ADR-001-dataset-visitas.md). Las seis visitas
de la etapa 3 quedan como casos de prueba de límites, fechas y desempates.

## Punto de partida

- Los dos motores conservaron datos tras reiniciar en Raspberry A y reprodujeron
  las salidas esperadas de Q1 y Q2 con seis visitas. El dataset de esta etapa tendrá
  más documentos, variación en las fechas y un manifiesto por tamaño.
  [Factibilidad](../../protocol/factibilidad.md)
- Los tamaños candidatos son 1 000, 5 000, 10 000, 25 000 y 50 000 visitas. La
  capacidad efectiva de la Pi y la matriz definitiva se comprobarán en el piloto.
- El generador se escribe para este repositorio. `dataset/data/` guarda los archivos
  generados y queda fuera de Git. La misma fuente de datos y los mismos IDs se
  reutilizan al cargar cada motor.

## Validación contra el playbook v1.3

Fuente: [Playbook EDGE-DB](../../protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf),
páginas 2–4, y [aclaración del profesor](../../protocol/README.md#pregunta-sobre-el-dataset-2026-11-16).
[ADR-001](../../protocol/decisiones/ADR-001-dataset-visitas.md) y
[DV-01](../../protocol/desviaciones.md) documentan la adaptación de `orders` a
`visitas` y la agrupación por año y medicamento.

| Requisito del playbook | Aplicación y evidencia prevista |
|---|---|
| §4–5, p. 2. Subconjuntos progresivos, semilla fija y distribución idéntica entre motores. | Usar el mismo archivo, hash y orden de carga por tamaño. Conservar los niveles de 1 000 a 50 000 como candidatos. Los 500 000 registros describen el antecedente. Diseñar tres niveles de anidamiento y cerca de tres medicamentos por visita como referencias de la forma y el volumen del arreglo. Registrar el promedio y la distribución observados por tamaño. |
| §5, p. 2. Documentos, total de ítems, tamaño del JSON, tamaño almacenado por motor, semilla y hash. | Registrar documentos, total de `medicamentos[]`, bytes del JSON, semilla y SHA-256 en el manifiesto. Guardar por motor el tamaño almacenado y documentar qué incluye la medición. Los pacientes distintos, la cobertura temporal y la selectividad ayudan a interpretar resultados. |
| §6.1, p. 2. Desanidar, filtrar, calcular y agrupar. Devolver suma, promedio y conteo. | Q1 desanida `medicamentos[]`, filtra `duracion_dias >= 60`, calcula `dosis_mg × tomas_por_dia` y devuelve los tres agregados por año y medicamento. Los dos motores deben calcular los agregados. Las sondas de factibilidad ya comprobaron suma y conteo. La consulta formal y el caso de prueba deben cubrir también el promedio. |
| §6.2, p. 2. Filtrar por estado y fechas, ordenar en sentido descendente y devolver el Top-1000. Registrar la configuración de memoria y disco temporal. | Q2 filtra visitas cerradas en el mismo rango, ordena por IMC descendente con desempate por ID y mantiene `LIMIT 1000` como criterio de referencia. Medir candidatos antes del límite. El campo de ordenamiento queda sin índice según ADR-001. Documentar los índices de filtro, los planes y los ajustes efectivos de memoria y uso de disco temporal. Cualquier cambio a la ventana o al límite se revisa en A-10 con su efecto sobre la comparabilidad. |
| §6, §10 y §12.1–13, pp. 2–4. Validación previa, operación secuencial y entregables reproducibles. | Generar y conservar los datos y resultados en la Mac. Ejecutar desde ahí la validación en Raspberry A con un motor a la vez. Comparar filas, conteos y hashes canónicos, con una regla común para números y empates. Guardar las consultas en `workloads/` y los manifiestos en `dataset/`. El runner y el CSV de benchmark corresponden a etapas posteriores. |

## Opciones y recomendación

**A-09.** Generar cada tamaño de forma independiente permite controlar cuántos
pacientes tiene cada archivo y mantenerlos proporcionales al tamaño con el mismo
modelo de generación. Usar una semilla derivada por tamaño hace reproducible cada
archivo. La selectividad y los grupos observados pueden variar entre tamaños.
Generar una vez el conjunto máximo y extraer subconjuntos anidados permite que cada visita del conjunto pequeño
permanezca en el siguiente. Recomiendo la segunda opción con un orden de selección
determinista e independiente de la fecha. Seleccionar por prefijos cronológicos
podría dejar al tamaño pequeño sin visitas en el periodo de Q2.

En 4.1 se decidirá si conviene seleccionar visitas o grupos de visitas por paciente.
La primera opción facilita alcanzar tamaños exactos. La segunda conserva el historial
completo de cada paciente seleccionado y puede dificultar alcanzar los tamaños
exactos si los historiales tienen diferentes longitudes. Antes de fijar el método
se comprobará la cobertura temporal, los pacientes distintos y las visitas por
paciente, la proporción de medicamentos que califican para Q1 y la cantidad y
proporción de visitas candidatas de Q2. Si el anidamiento altera demasiado las
visitas por paciente o la selectividad de los tamaños pequeños, conviene usar
generaciones independientes con pacientes proporcionales y un periodo común. Esa
opción se evaluará frente al requisito de subconjuntos progresivos del §5 y se
documentará en A-09 si se adopta. El orden de carga será común a ambos motores
por tamaño y quedará registrado en el manifiesto.

**A-10.** Mantener inicialmente Top-1000 y un periodo fijo permite comparar resultados
bajo la misma consulta. Se registrará cuántas visitas pasan los filtros antes del
límite y cuántas devuelve Q2. Si un tamaño tiene pocos candidatos, se evaluará en
4.3 si reportarlo tal cual satisface el objetivo de la carga de ordenamiento. Cualquier
cambio del límite o periodo se decidirá y documentará antes de medir.

## Plan por paso

| Paso | Trabajo | Verificación |
|---|---|---|
| 4.1 · Subconjuntos | Comparar las unidades de selección y fijar periodo, tamaños candidatos, relación entre pacientes y visitas y orden de carga. | ADR de A-09, controles de pertenencia y distribución. |
| 4.2 · Generador y manifiesto | Implementar las visitas sintéticas y un manifiesto por tamaño. Registrar semilla, documentos, pacientes distintos, fechas, medicamentos, grupos de Q1, candidatos de Q2, bytes y SHA-256. | Dos ejecuciones con los mismos parámetros dan los mismos hashes. |
| 4.3 · Top-1000 | Contar candidatos antes de aplicar el límite y revisar qué carga representa Q2 por tamaño. | ADR de A-10 y desviación si procede. |
| 4.4 · Consultas y carga | Implementar la carga del mismo archivo, las consultas y los índices de ambos motores. Verificar conteo e IDs cargados y guardar tamaño almacenado y tiempo de carga. Verificar suma, promedio y conteo de Q1 y Top-1000 de Q2. Fijar tipos numéricos, periodo, orden, desempate y representación canónica. Registrar memoria y disco temporal. | Casos de frontera y comprobación de planes. |
| 4.5 · Equivalencia en la Pi | Ejecutar Q1 y Q2 en Raspberry A, con un motor a la vez, en el tamaño mínimo y uno mayor verificable, y extender la comprobación a cada tamaño que se use. | Resultado canónico y SHA-256 coincidentes entre motores. Guardar los planes y documentar cualquier celda que falle. |

## Criterios de cierre

- A-09 y A-10 revisadas y documentadas antes de usarlas en las mediciones.
- Generador reproducible y manifiestos capaces de explicar cambios de selectividad
  o cobertura al aumentar el tamaño. Tamaño almacenado registrado por motor.
- Carga y consultas verificadas desde la Mac en la Pi, incluido el promedio de Q1. Toda discrepancia entre motores se
  documenta y queda resuelta antes de medir rendimiento para ese tamaño.
