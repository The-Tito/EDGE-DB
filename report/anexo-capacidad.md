# Capacidad operativa de Raspberry A

Con 50 000 visitas, MongoDB completó Q2 con todos los niveles de concurrencia ensayados. El mayor rendimiento mediano observado en esa serie se obtuvo con cinco clientes. A partir de seis aumentó el tiempo de respuesta y bajó ligeramente la cantidad de consultas completadas por segundo. En Q1, con seis clientes ambos intentos registraron un timeout del cliente. Las consultas se ejecutaron en la Raspberry Pi Zero 2 W con disipador, un motor a la vez y clientes en la Mac por USB. [Tablas por motor, consulta y montaje](tablas/capacidad.md)

## Límites observados

| Motor y consulta | Volumen con un cliente | Concurrencia con 50 000 visitas |
|---|---|---|
| MongoDB · Q1 | Resultado mixto con 100 000. En el montaje reanudado hubo cinco corridas completas y un timeout. A 125 000 ambos intentos agotaron el plazo. | Cinco clientes completaron el sondeo y todas sus confirmaciones. A seis se repitió el timeout del cliente. |
| MongoDB · Q2 | Completó las cinco corridas con 400 000, techo de la exploración. | Completó las cinco con 16, el mayor nivel ensayado. El primer escalón con rendimientos decrecientes fue el paso de cinco a seis. |
| PostgreSQL · Q1 | A 100 000 pasó el sondeo y fallaron las dos confirmaciones. A 125 000 se cancelaron ambos intentos. El volumen estable entre el control de 50 000 y el nivel mixto queda abierto. | Cinco clientes completaron el sondeo y todas sus confirmaciones. El perfil disponía de cinco plazas para la cuenta de carga. |
| PostgreSQL · Q2 | Completó cinco corridas a 100 000. A 125 000 se cancelaron ambos calentamientos. El intervalo observado abarca el protocolo completo, incluido el calentamiento. | Cinco clientes completaron el sondeo y todas sus confirmaciones, hasta el techo de conexiones del perfil. |

Los conteos de la tabla de límites corresponden al montaje definitivo de cada bloque. Las tablas detalladas conservan también los controles iniciales y las pausas previas al arranque. Los recibos verifican que MongoDB llegó a cargar e indexar 400 000 visitas y PostgreSQL, 200 000. PostgreSQL llegó hasta el escalón de carga de 200 000. Ambos motores pasaron directamente de 50 000 a 100 000. Para Q1 en ambos motores queda sin confirmar con cinco repeticiones un máximo estable de volumen por debajo del nivel mixto. [Tablas y conteos](tablas/capacidad.md) · [Recibos de carga](../results/raw/capacidad/edge-a-20261127/recibos) · [Plazas de PostgreSQL](../results/raw/capacidad/edge-a-20261127/concurrencia/postgres/plazas-disponibles.txt)

## Qué explica el comportamiento

En Q2 de MongoDB, al pasar de cinco a seis clientes, los intervalos intercuartílicos del P95 quedan separados mientras cae el rendimiento mediano. La CPU media ya estaba cerca del total disponible. Con 16 clientes subió de nuevo el P95 y siguió bajando el rendimiento. Dentro del bloque de volumen reanudado de MongoDB Q2, al pasar del control a 400 000 visitas con un solo cliente descendieron tanto la mediana del uso medio de CPU como la mediana de la memoria mínima disponible. El kernel carecía de la interfaz PSI y las escrituras medidas corresponden a la tarjeta completa. La telemetría permite describir los niveles de CPU, memoria disponible y E/S, pero atribuir la espera a un componente concreto requiere más evidencia. [Tablas de recursos](tablas/capacidad.md) · [Alcance de la instrumentación](../results/raw/capacidad/edge-a-20261127/README.md)

En PostgreSQL Q1 con cinco clientes, la mediana de escrituras superó los cuatro GB por ventana y la CPU media se acercó al total disponible. El contador incluye la actividad del dispositivo completo. La campaña carece de una medición que atribuya esos bytes a una operación interna de PostgreSQL. [Tabla de PostgreSQL Q1](tablas/capacidad.md#postgresql--q1)

El plazo fue de cinco segundos por consulta. MongoDB lo aplicó en el cliente y PostgreSQL en el servidor. Las cancelaciones pueden ocurrir durante la preparación, el calentamiento o la medición. En PostgreSQL Q1 a 200 000 visitas, ambas cancelaciones ocurrieron en la preparación del cliente, antes de ejecutar la consulta medida. Las dos interrupciones por temperatura ocurrieron al esperar la banda de inicio. El contador OOM quedó en cero en todas las lecturas finales disponibles. Las conclusiones de capacidad corresponden a ventanas de 300 segundos en Q1 y 30 segundos en Q2. Las ventanas cortas con pocas respuestas limitan la interpretación de percentiles extremos, especialmente P99. [Protocolo](../context/etapas/extra-capacidad.md) · [Intentos individuales](../results/raw/capacidad/edge-a-20261127) · [Cobertura de OOM](tablas/capacidad.md)

## Curvas de rendimiento y latencia

Cada punto representa la mediana entre corridas válidas de la misma condición. Las barras abarcan los cuartiles inclusivos. La columna izquierda usa el montaje reanudado para MongoDB y el inicial para PostgreSQL. La derecha usa el bloque de concurrencia. Los niveles con cero válidas aparecen en las tablas. Las líneas unen niveles ensayados.

![Q1, rendimiento y P95 frente a volumen y concurrencia](../results/figures/capacidad-edge-a/q1.png)

![Q2, rendimiento y P95 frente a volumen y concurrencia](../results/figures/capacidad-edge-a/q2.png)

Para reproducir las tablas y curvas desde la raíz del repositorio, ejecutar `python -m runner.anexo_capacidad` con Matplotlib instalado. El generador coteja los identificadores y estados de las matrices con los metadatos individuales. [Generador](../runner/anexo_capacidad.py)

[Ensayo complementario de presión de memoria con 400 000 visitas](prueba-presion-memoria.md)
