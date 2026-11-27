# Runner de Raspberry A

El paso 5.1 ejecuta desde la Mac una consulta con un cliente. Se usa una base
de ensayo ya cargada y la comparación de la etapa 4 como referencia.
El archivo `config.yaml` contiene tiempos para la prueba instrumental.
A-11 fijará los valores de las corridas del piloto y de la matriz.

## Ejecutar

Prepara el motor y el túnel USB según [la guía de carga](../workloads/README.md).
Instala las dependencias en el entorno de la Mac. Coloca el recibo de
`dataset.cargar` en el archivo indicado a continuación.

```sh
.venv/bin/python -m pip install -r runner/requirements.txt
.venv/bin/python -m runner.minimo \
  --carga /ruta/a/mongo-carga.json \
  --referencia results/raw/validacion/dataset-edge-a-20261127/visitas-1000/comparacion.json \
  --consulta q1
```

Se requiere acceso SSH no interactivo a la Pi y sudo para que el muestreador
lea el firmware. Se verifica el dispositivo, el arranque, el indicador de
OOM, la huella de la carga y el resultado canónico.

## Interpretar los archivos

- `corrida.csv` contiene la cabecera de §12.2 y una fila. Las columnas de
  energía quedan vacías según DV-02.
- `latencias.csv` contiene los nanosegundos de cada consulta. La latencia
  empieza al invocar el cliente y termina al recibir la respuesta completa.
  La comprobación de igualdad de cada respuesta queda fuera de la latencia.
  La duración real medida incluye la última respuesta y el costo del bucle
  de la Mac. El throughput es el número de consultas completas dividido por
  esa duración. P50, P95 y P99 usan rango más cercano.
- `telemetria.csv` se conserva completa. `meta.json` registra la ventana
  elegida y las muestras que quedaron dentro. La CPU usa intervalos con
  ambos extremos en la ventana. Los bytes de E/S son la diferencia de
  sectores entre la primera y la última muestra interior. La memoria se
  convierte de KiB a MB decimales.
- `reloj.csv` registra el RTT de la sonda SSH y el desfase civil.
  El tiempo monotónico de la Mac y el uptime de la Pi delimitan las
  muestras de la carga. El RTT de la sonda SSH se distingue de la latencia
  de las consultas.

En este paso, un error deja los archivos disponibles y el estado en
`meta.json`. El paso 5.2 añadirá concurrencia, parada durante la medición y
recuperación con checkpoints.

## Concurrencia y recuperación (5.2)

```sh
.venv/bin/python -m runner.matriz \
  --carga /ruta/a/mongo-carga.json \
  --referencia results/raw/validacion/dataset-edge-a-20261127/visitas-1000/comparacion.json \
  --consulta q1 --salida results/raw/mi-campana
```

La configuración marca la progresión de 1, 2 y 5 procesos cliente. Cada
proceso abre su conexión desde la Mac, valida el calentamiento y mide dentro
de una ventana monotónica común. Los percentiles combinan las latencias
individuales de todos los clientes. El throughput divide las respuestas
completas entre la duración compartida, incluida la última respuesta si
termina después del plazo de lanzamiento de consultas.

La telemetría llega a la Mac durante el calentamiento, la medición y el
enfriamiento. El coordinador cancela los clientes si llega al umbral de
temperatura o detecta un aviso activo de voltaje, frecuencia o temperatura,
un aviso histórico nuevo, un OOM, la desaparición del motor o la pérdida
del canal de telemetría o de un cliente. Verifica el identificador de
arranque y los contadores antes y después. Un campo sin verificar queda
vacío en el CSV. El intervalo de muestreo es de un segundo. Los límites
configurados para 5.2 son instrumentales y se revisarán con A-11.

Para reanudar, ejecuta el mismo comando con la misma carpeta de salida
después de recuperar la conexión o corregir la causa. Cada intento
conserva su `run_id` y sus propios archivos. Un intento interrumpido
se conserva y la repetición pendiente recibe un identificador nuevo.
Si el coordinador desaparece antes de guardar el estado final, al
volver se registra el intento abierto como `interrupted`. Una repetición
completada se omite al reanudar. El CSV de 35 columnas se reconstruye de
los estados persistidos en `meta.json`, que se publican de forma atómica.
La carpeta queda vinculada a una configuración, un motor, una consulta y
un dataset. Usa otra carpeta si cambia alguno de esos elementos.

## Piloto de la etapa 5

El piloto añade una condición térmica de inicio, conserva las latencias de
calentamiento y puede registrar el costo directo del muestreador durante la
carga. El tamaño, la consulta y la concurrencia de cada campaña se
documentan en [el procedimiento del piloto](piloto/README.md).
