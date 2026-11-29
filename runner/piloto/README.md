# Piloto en Raspberry A

El coordinador selecciona las celdas de 5.3 para un motor ya montado. Usa los
datasets de 1 000 y 50 000 visitas y las referencias de Q1 y Q2 de la etapa 4.
Cada tamaño y consulta tiene tres repeticiones con un cliente. En 50 000
visitas se prueba también con dos y cinco clientes. La campaña avanza
por concurrencia después de completar la anterior. Un intento con error
detiene la campaña y queda registrado en el CSV.

Prepara un motor y su túnel desde la Mac según [la guía de carga](../../workloads/README.md).
Guarda los dos recibos de carga en un directorio de la Mac. Los nombres son
`mongo-1000.json` y `mongo-50000.json` o sus equivalentes con prefijo `postgres`.
El directorio de salida contiene campañas independientes por motor, tamaño y
consulta. Se puede reanudar con el mismo comando después de resolver una
interrupción.

```sh
.venv/bin/python -m runner.piloto.ejecutar mongo \
  --recibos /ruta/recibos --salida results/raw/piloto/mi-corrida
```

Retira MongoDB y verifica la limpieza antes de instalar PostgreSQL. Ejecuta
el mismo comando con `postgres` y los recibos correspondientes. El resumen
se genera desde las series crudas:

```sh
.venv/bin/python -m runner.piloto.resumir results/raw/piloto/mi-corrida
```

La configuración de [base.yaml](base.yaml) usa ventanas exploratorias. El
runner confirma tres lecturas del SoC a 46 °C o menos antes de iniciar e
interrumpe si se llega a 70 °C. Los 90 s son el tiempo máximo de espera de
esa banda. Se guardan los tiempos reales de calentamiento, medición y
enfriamiento y los registros de la espera previa. Las latencias del
calentamiento se guardan aparte y quedan fuera de los percentiles medidos.

El costo directo del muestreador se estima con su tiempo de CPU y el de
sus procesos hijo que ya terminaron, dividido por la duración entre la primera
y última muestra de la ventana. El resultado se expresa como porcentaje
de un núcleo. El RSS es el máximo observado del proceso muestreador.
La lectura no cubre el costo de SSH ni determina cuánto cambia el throughput
si se desactiva la telemetría.
