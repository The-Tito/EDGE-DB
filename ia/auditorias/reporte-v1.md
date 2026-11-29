# Auditoría técnica de la V1 del reporte

La revisión independiente recalculó las medianas, el IQR y los conteos de
las 16 celdas desde los CSV de las 80 corridas formales y comprobó que
coinciden con las tablas publicadas al redondeo indicado. El generador
verificó el conteo de las latencias individuales frente a los metadatos.

Se incorporaron las siguientes precisiones al texto.

- La campaña inicial excluida conserva ocho corridas completas y una
  interrumpida. El recuento formal se refiere a la campaña final.
- La evidencia de CPU permite interpretar la contención bajo carga. La
  evidencia de rendimientos decrecientes se vincula al extra de capacidad.
- El ordenamiento externo procede del plan de validación. Las escrituras
  de la matriz pertenecen al contador de la microSD completa.
- Se distingue el reposo empleado para seleccionar DietPi de la línea base
  y la matriz con el intercambio desactivado.
- La referencia formal es la huella canónica compartida por los motores.
  Se aclara el cambio de filas devueltas al comparar tamaños de Q2.
- Se comprobó con marcas monotónicas que el OOM de MongoDB ocurrió
  después del escalón interrumpido y en el mismo arranque.

Se compiló el PDF y se inspeccionaron visualmente las siete páginas.
La revisión humana del informe queda pendiente.

## Revisión posterior con el antecedente

Se usó la entrega anterior como referencia de estructura. La nueva tabla de
planes se comprobó con las salidas de validación de 50 000 visitas de ambos
motores. Se cotejaron los 48 grupos de Q1, los 9 280 documentos examinados
en Q2 por MongoDB, el método de ordenamiento y el uso de bloques temporales
en PostgreSQL. Se distinguió la ventana nominal de la duración usada en la
tasa de respuestas y se amplió la precisión de los tamaños almacenados de
los recibos. Se agregaron las recomendaciones con sus fuentes y una guía
de acceso a los archivos de evidencia. El PDF revisado se recompiló e
inspeccionó página por página.

## Revisión crítica con Claude Code (2026-11-28)

Se regeneraron `report/generados/` y `results/processed/edge-a-20261127-v2.json` desde los crudos y
coincidieron byte a byte con lo versionado. Se aplicó la lista de `.claude/agents/auditor-reporte.md`.

| # | Afirmación original | Clase | Evidencia | Corrección |
|---|---|---|---|---|
| 1 | Tabla de ocupación comparable entre motores | CONTRADICTORIA | `recibos/mongo-1000.json`: 4096 bytes de datos; `dataset/cargar.py` sin checkpoint | Aclaración y D-50 |
| 2 | Solo MongoDB Q2 con 400 000 visitas | EXAGERADA | `report/tablas/capacidad.md`: PostgreSQL falla desde 125 000 por `QueryCanceled` | Límites de ambos motores y plazo |
| 3 | OOM de MongoDB equiparado al de PostgreSQL | EXAGERADA | `kernel-recuperado.log`: 2 h 17 min 33 s después; mismo arranque que el OOM de PostgreSQL | Se acota su atribución |
| 4 | «400 000», «dieciséis», «seis clientes» | Cifras a mano | `main.tex` | Macros desde `report/generar.py` |
| 5 | Indicador de firmware sin valor | SIN EVIDENCIA | `throttling_flags = 0x0` en 80 de 80 corridas | Se informa |
| 6 | Escrituras de PostgreSQL Q1 solo con cinco clientes | SIN EVIDENCIA | Mediana de 2,03 y 1,99 MB con uno y dos clientes | Hipótesis explícita |
| 7 | Ventaja en Q2 ligada a escrituras de Q1 | CONTRADICTORIA | Consultas distintas | Ejemplo de Q1 |
| 8 | M4 sin mención de Raspberry B | EXAGERADA | A-12 | Se declara |
| 9 | Recomendación de concurrencia sin umbral | GENÉRICA | Rendimiento estable desde cinco clientes en MongoDB Q2 | Umbral concreto |
| 10 | «PostgreSQL validó Q1 hasta 100 000» | EXAGERADA | 1 de 3 intentos válidos | Se cita el conteo |
| 11 | «La frecuencia cae» en Q2 | CONTRADICTORIA | Variaciones de 0,002 MHz con escala automática | Escala común |
| 12 | «El rango viable depende de…» | GENÉRICA | Regla 10 del CLAUDE.md | Límites medidos |

Pendientes que no se resuelven con texto: ocupación de MongoDB tras checkpoint, gobernador de
frecuencia sin registrar y verificación de la hipótesis de escrituras con `vm.dirty_*` y
`log_temp_files`. La revisión humana del informe sigue pendiente.
