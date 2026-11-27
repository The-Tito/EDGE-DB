# Runner de Raspberry A

El paso 5.1 ejecuta desde la Mac una consulta con un cliente. Se usa una base
de ensayo ya cargada y la comparación de la etapa 4 como referencia.
El archivo `config.yaml` contiene tiempos para la prueba instrumental.
Los parámetros de la matriz de Raspberry A están en `final.yaml`.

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

## Matriz final en Raspberry A (6.1)

Verifica el montaje activo y genera el recibo nuevo según
[el plan de etapa 6](../context/etapas/etapa-6.md). Ejecuta una campaña
por motor, tamaño y consulta desde la raíz del repositorio.

```sh
.venv/bin/python -m runner.final mongo --visitas 50000 --consulta q1 \
  --carga /ruta/al/recibo-mongo-50000.json \
  --salida results/raw/matriz/edge-a
```

El runner usa la referencia de etapa 4 y la configuración de
[`final.yaml`](final.yaml). Los archivos se guardan bajo
`<salida>/<motor>/visitas-<cantidad>/<consulta>/`. El recibo y la carga
activa deben coincidir con la huella esperada. Si la versión conectada
difiere de la fijada, el intento falla antes del calentamiento.

Al completar la primera válida de una celda, el runner imprime la ruta
del intento y sale con código **3**. Revisa en esa ruta el `meta.json`,
la serie de telemetría y el número de respuestas antes de relanzar el mismo
comando con `--revisada RUN_ID`, usando el nombre del directorio como
identificador. El runner registra la revisión en `revision.json` y
continúa desde la repetición 2. Al avanzar a la siguiente concurrencia
aplica la misma pausa. Relanzar sin registrar una revisión pendiente
conserva la pausa y la primera corrida.

Una interrupción o fallo sale con código **1** y conserva el intento.
Tras resolver la causa se reanuda con la misma carpeta. El código **0**
indica que la campaña completó todas sus repeticiones.
