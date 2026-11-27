# ADR-008 · Subconjuntos progresivos de visitas por paciente

Propuesto el 2026-11-27 para A-09, paso 4.1 de T-06. Pendiente de aprobación
del alumno. [Playbook, §§4–5](../EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf) ·
[Esquema de visitas](ADR-001-dataset-visitas.md)

## Contexto

El playbook pide subconjuntos progresivos con semilla fija y distribución
idéntica entre motores. Los tamaños candidatos son 1 000, 5 000, 10 000,
25 000 y 50 000 visitas. La forma de seleccionarlas puede cambiar la cantidad
de pacientes, los grupos de Q1 y las visitas que pasan el filtro de Q2.
Cada tamaño se cargará desde el mismo archivo en MongoDB y PostgreSQL.

## Opciones

| Método | Ventaja | Efecto sobre la comparación |
|---|---|---|
| Generar cada tamaño de forma independiente | Permite definir la relación pacientes/visitas de cada tamaño con un modelo común. | Entre tamaños cambian las visitas y pueden cambiar los grupos o la selectividad por la realización de la semilla. |
| Tomar prefijos por visita en orden pseudoaleatorio | Mantiene tamaños exactos y pertenencia anidada. | Puede dejar incompletas las visitas de un paciente en los conjuntos pequeños. |
| Incorporar pacientes con todas sus visitas al generar la base | Mantiene la pertenencia anidada y conserva las visitas de cada paciente seleccionado. | Para obtener tamaños exactos se debe limitar el número de visitas del último paciente de cada tramo. |

Un prefijo ordenado por fecha podría cambiar sistemáticamente la cobertura
temporal al aumentar el tamaño. La selección propuesta parte del paciente y
usa el mismo periodo de generación en todos los tramos.

## Decisión propuesta

1. Generar en la Mac un conjunto maestro de 50 000 visitas sintéticas y
   formar tamaños progresivos mediante cinco tramos. Cada tramo incorpora
   pacientes nuevos hasta alcanzar el corte siguiente de la lista fija.
   Los tramos añaden 1 000, 4 000, 5 000, 15 000 y 25 000 visitas.
2. Sortear de forma uniforme entre una y cinco visitas por paciente como
   supuesto sintético inicial. Si el sorteo supera las plazas libres del
   tramo, generar para ese último paciente solo las visitas que caben. Así
   se ajustan hasta cuatro visitas en un solo paciente por tramo. Se informa
   cuántos pacientes tuvieron ese ajuste. Se consideraron cuotas exactas
   por longitud de historial. El sorteo reproduce un modelo común con un
   ajuste acotado y permite observar la variación de cada tamaño. Los pacientes
   y visitas ya generados conservan sus identificadores en tamaños posteriores.
3. Usar una semilla fija y versionada, con un periodo sintético común
   propuesto desde `2023-01-01T00:00:00Z` inclusive hasta
   `2027-01-01T00:00:00Z` exclusivo. El año UTC 2026 será la ventana inicial
   de referencia de Q2, coherente con las sondas. A-10 evaluará sus candidatos
   con el dataset generado. Las fechas no dependen del reloj de ejecución.
4. Barajar las visitas dentro de cada tramo de forma reproducible con un flujo
   de semilla separado de la generación de datos. Concatenar los tramos conserva
   el orden de inserción al aumentar el volumen y evita ordenar por fecha. El
   orden queda aleatorizado dentro de cada tramo. Ambos motores reciben el mismo
   archivo UTF-8 en formato NDJSON con el mismo orden y hash. Exportar un solo
   tamaño debe producir el mismo archivo que exportar los cinco niveles.

La distribución de visitas por paciente y el periodo son supuestos del
experimento con datos sintéticos. La selección se comprobará antes de
interpretar diferencias de rendimiento entre tamaños.

## Verificación en 4.2

- Comprobar cantidades exactas, IDs únicos, inclusión entre tamaños
  consecutivos y que cada paciente seleccionado conserva todas sus
  visitas del conjunto maestro. Verificar que cada NDJSON pequeño es un
  prefijo del siguiente. Dos generaciones con la misma versión y
  parámetros deben coincidir byte por byte.
- Registrar por tamaño la semilla, SHA-256 y bytes del archivo, documentos,
  pacientes distintos, histograma de visitas por paciente, cobertura por
  año y mes, total y distribución de medicamentos por visita, elementos que
  cumplen el filtro y grupos de Q1, y visitas candidatas y proporción para
  Q2 antes del límite.
- Si hay diferencias relevantes de cobertura o selectividad, registrarlas
  antes de usar el tamaño y revisar el diseño en A-09. Conservar la semilla
  de referencia al diagnosticar las diferencias. Registrar aparte
  los bytes almacenados en cada motor al cargarlo. El piloto determinará
  cuáles de los tamaños candidatos se incorporan a la matriz.
