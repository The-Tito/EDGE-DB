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
