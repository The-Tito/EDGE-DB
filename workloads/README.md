# Carga y validación de Q1 y Q2

Los clientes se ejecutan en la Mac. Los motores se montan uno a la vez en la
Raspberry A y escuchan en loopback. Usa una base de ensayo nueva por motor y
tamaño y reserva la base para esta carga y sus consultas de solo lectura.
[Arquitectura de ejecución](../protocol/decisiones/ADR-002-arquitectura-ejecucion.md)

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r workloads/requirements.txt
```

## MongoDB

Abre desde la Mac un túnel SSH por USB hacia el puerto del motor.

```sh
ssh -NT -L 127.0.0.1:37018:127.0.0.1:27018 edge-a-usb
```

En otra terminal en la raíz del repo, usa el dataset verificado y guarda los
resultados fuera del directorio de datos. La base se crea al cargar por primera vez.

```sh
export EDGE_MONGO_URI='mongodb://127.0.0.1:37018/?directConnection=true'
.venv/bin/python -m dataset.cargar mongo dataset/data/visitas-1000 --base edge_visitas_1000 > mongo-carga.json
.venv/bin/python -m workloads.verificar capturar mongo-carga.json > mongo-resultados.json
```

Detén y retira MongoDB. Verifica la limpieza en la Pi antes de montar PostgreSQL.

## PostgreSQL

Prepara una base vacía y un usuario autorizado a crear la tabla y sus índices.
La instancia de prueba debe aceptar conexiones locales en loopback TCP.
Abre el túnel por USB y configura el DSN en la Mac. Guarda la contraseña
fuera del repo, por ejemplo mediante `PGPASSFILE`.

```sh
ssh -NT -L 127.0.0.1:35432:127.0.0.1:5432 edge-a-usb
```

```sh
export EDGE_PG_DSN='host=127.0.0.1 port=35432 user=edge_experimento'
.venv/bin/python -m dataset.cargar postgres dataset/data/visitas-1000 --base edge_visitas_1000 > postgres-carga.json
.venv/bin/python -m workloads.verificar capturar postgres-carga.json > postgres-resultados.json
.venv/bin/python -m workloads.verificar comparar mongo-resultados.json postgres-resultados.json > comparacion.json
```

## Qué registran los scripts

- La carga valida el SHA-256 y el número de documentos del NDJSON antes de
  insertar. Inserta en el orden del archivo, crea los índices y coteja todos
  los ID. La transacción de PostgreSQL publica la tabla. MongoDB prepara una
  colección temporal y la renombra cuando está completa. Una tabla o colección
  `visitas` existente se conserva. La carga deja el SHA-256 vinculado a la
  tabla o colección y la captura lo coteja junto con el conteo. La base
  de prueba debe quedar de solo lectura entre carga y captura.
- Los segundos incluyen la inserción, los índices, la verificación de ID y
  la lectura del tamaño almacenado. PostgreSQL actualiza estadísticas con
  `ANALYZE` en la transacción de carga. La preparación de benchmark puede
  incluir `VACUUM ANALYZE` fuera de esa transacción y debe quedar registrada.
  PostgreSQL registra el tamaño de la tabla, TOAST e índices y
  MongoDB el almacenamiento asignado a los datos y sus índices según
  `collStats`. Son métricas con las definiciones de cada motor.
- La captura guarda la configuración efectiva, los resultados canónicos
  y los planes `executionStats` y `EXPLAIN (ANALYZE, BUFFERS, SETTINGS)`.
  En MongoDB se registra la caché de WiredTiger declarada al arrancar y
  se permite el uso de disco temporal con `allowDiskUse: true`.
  La captura de planes ejecuta las consultas otra vez. El benchmark medirá
  las latencias con su runner.
- La comparación exige el mismo SHA-256 del archivo de entrada y los mismos
  resultados canónicos. Ambas salidas se contrastan primero con el
  manifiesto en número de filas de Q2 y conteos por grupo de Q1. Q1 verifica el promedio nativo frente a suma/conteo
  con tolerancia de `1e-9` y compara una representación decimal común.
  Q2 conserva la secuencia devuelta por el motor y normaliza la
  representación numérica del IMC.

## Caso de frontera

```sh
.venv/bin/python -m workloads.fronteras /tmp/edge-fronteras
```

Carga ese directorio con los mismos comandos. Q1 entrega tres grupos.
Para 2026 y fármaco A se espera suma 37, conteo 3 y promedio 37/3.
Q2 tiene 1 003 candidatas. Debe empezar con los ID 2, 3 y 1 y
terminar en el ID 1006. Los ID 1007–1009 quedan fuera pese a empatar en IMC.
Los ID 4, 5 y 6 prueban exclusiones por estado y por ambos extremos del periodo.
