# ADR-001 · Dataset: esquema lógico de `visitas` con datos generados de nuevo

- **Estado:** aceptado (revisado y aprobado por el alumno el 2026-11-21)
- **Fecha:** 2026-11-21 (decisión tomada el 2026-11-16)
- **Decisiones:** D-01, D-02, D-26 · **Supuesto:** S7 · **Playbook:** §5 · **Evidencia:** EV-01
- **Desviación asociada:** DV-01 (se registra en `protocol/desviaciones.md`, paso 0.3)

## Contexto

El playbook §5 pide «conservar el esquema lógico del experimento antecedente» y enseguida describe
`orders`: `order_id`, `timestamp`, `customer` (con geolocalización), un arreglo `items`, `payment` y
`metadata`, con 500 000 registros, tres niveles de anidamiento y ~3 ítems por registro. Ese es el
antecedente del playbook, no el nuestro: el experimento anterior del alumno usó el documento `visitas` del
proyecto Bariatría (una visita clínica con sus estudios, medicación y resumen de peso e IMC).

Se preguntó al profesor cuál usar. Respondió el 2026-11-16: «Lógico. Digamos así. Tenemos unos [datos] los
metemos en la bd luego consultamos» (EV-01). Lo que se conserva es el **esquema lógico** (forma del
documento y patrón de las consultas), no un archivo de datos. La respuesta no excluye `orders`, así que la
elección es del alumno y se justifica aquí.

## Opciones consideradas

| Opción | A favor | En contra |
|---|---|---|
| **A. `visitas` (antecedente propio) con datos nuevos** | Es literalmente «el experimento antecedente» de este alumno. Su forma cubre lo que piden Q1 (arreglo homogéneo de ~3 elementos con un filtro y un cálculo por elemento) y Q2 (campo numérico sin índice y un filtro por estado y periodo). Diferencia la entrega de las del grupo. El caso de uso es de borde de verdad: una clínica pequeña con datos de salud que no deben salir del sitio | No coincide con los nombres de campo del playbook: hay que documentar la equivalencia y la desviación. No tiene geolocalización |
| B. `orders` del playbook | Cumple la letra del §5; las consultas se escriben tal cual | Es el mismo dataset que el resto del grupo (riesgo de «coincidencias conceptuales»); la motivación de cómputo de borde es débil; no es el antecedente del alumno |
| C. Un caso nuevo | Libertad total de diseño | Contradice «conservar el esquema lógico»; sin antecedente con el cual comparar |
| D. Reutilizar el archivo de 500 000 visitas del antecedente | Ahorra el generador | Las copias de archivos entre entregas invalidan la entrega; además no cabe en la Pi y los subconjuntos deben generarse con semilla |

## Decisión

**Opción A.** Se usa el esquema lógico de `visitas` y los datos se generan de nuevo con un generador
escrito para este repositorio (D-03), con semilla fija y subconjuntos progresivos idénticos para ambos
motores (playbook §5).

Del antecedente se conserva el **conocimiento**, no los archivos. En particular, una lección que fija la
forma del documento: en el antecedente, Q1 primero desanidaba `estudios[]`, que es **polimórfico** (cada
tipo de estudio tiene campos distintos); en el 70 % de los elementos el campo del filtro no existía y Q1
medía una carga más ligera que la pedida. Por eso Q1 desanida **`medicamentos[]`**, un arreglo de elementos
con la misma forma (~3 por visita).

### Equivalencia con `orders`, por lo que hace cada consulta

Lo que se mide es el trabajo del motor (desanidar, filtrar, calcular, agrupar, ordenar), no el
significado del campo: un pago no es un IMC, pero en Q2 los dos son «el campo numérico sin índice por el
que se ordena». La equivalencia es orientativa; la definitiva, campo a campo y con las consultas exactas
validadas en ambos motores, se escribe en la etapa 4 (D-22).

**Q1 · desanidar, filtrar, calcular y agrupar (CPU), playbook §6.1**

| Lo que hace la consulta | Playbook (`orders`) | `visitas` |
|---|---|---|
| Desanidar un arreglo de ~3 elementos | `items[]` | `medicamentos[]` |
| Filtrar los elementos | `price > 50` | `duracion_dias >= 60` (medicación crónica) |
| Calcular por elemento | `qty × price` | `dosis_mg × tomas_por_dia` (dosis diaria) |
| Agrupar | país × categoría | año × medicamento |

**Q2 · filtrar, ordenar y Top-1000 (memoria e I/O), playbook §6.2**

| Lo que hace la consulta | Playbook (`orders`) | `visitas` |
|---|---|---|
| Filtrar por estado | órdenes completadas (`metadata`) | visitas cerradas (`estado`) |
| Filtrar por periodo | `timestamp` | `fecha` |
| Ordenar por un campo numérico sin índice | `payment.final_total` | `resumen.imc` |

**Sin equivalente:** la geolocalización de `customer`. En el playbook solo sirve como clave de agrupación de
Q1 (país); aquí esa función la cumple año × medicamento → DV-01. Los tres niveles de anidamiento del §5
se cumplen sin ella (`estudios[].mediciones.presion.sistolica`).

**Alternativa descartada (D-26):** agregar un campo de ubicación inventado (por ejemplo, el municipio del
paciente) para agrupar como el playbook. Ninguna consulta del dominio de una sola clínica lo usaría; sería
un campo creado solo para imitar la letra del playbook.

## Consecuencias

- **DV-01:** el dataset difiere del §5 en nombres de campo y en la falta de geolocalización. Se declara en
  `protocol/desviaciones.md` y en el reporte; no se oculta.
- **Generador nuevo** en `dataset/` (T-06), con su manifiesto: número de documentos, total de elementos de
  `medicamentos[]`, tamaño del JSON, semilla y hash (playbook §5). Los datos no se versionan
  (`dataset/data/` en `.gitignore`).
- **Carga de la agrupación:** como la clave de Q1 cambia, lo que la hace comparable es el número de grupos
  que el motor mantiene en memoria (en el antecedente, año × medicamento dio 144 grupos con 500 000
  visitas; con 1 000 a 50 000 pueden ser menos). Se medirá y reportará el número de grupos por tamaño de
  dataset (ADR de consultas, etapa 4).
- **Tamaños:** los 1 000 a 50 000 documentos del playbook son candidatos; cómo se forman los subconjuntos es
  la decisión abierta A-09 (etapa 4).
- **Q2 con pocos documentos:** con 1 000 visitas no hay 1 000 candidatos para el Top-1000; se analiza en
  A-10 (S10).
- **Las distribuciones no son datos reales de la clínica.** Es un supuesto declarado del experimento.
- Las consultas exactas (Q1 = P15, Q2 = P14, D-04) se fijan en su propio ADR en la etapa 4.
