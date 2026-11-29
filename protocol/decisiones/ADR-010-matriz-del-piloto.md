# ADR-010 · Alcance y ventanas de la matriz en Raspberry A

Aceptado el 2026-11-27 tras la validación del piloto y la indicación del
alumno de continuar. D-48 cierra A-11 para Raspberry A.
[Plan de la etapa 5](../../context/etapas/etapa-5.md)

## Piloto realizado

Raspberry A con disipador, alimentación y Ethernet USB desde la Mac. Se
ejecutaron MongoDB 7.0.40 y PostgreSQL 17.12 por separado. Cada motor usó
Q1 y Q2 con 1 000 y 50 000 visitas. Se hicieron tres repeticiones por celda
piloto con un cliente en ambos volúmenes y con dos y cinco en el mayor.
Se verificaron las respuestas contra las huellas canónicas de la etapa 4.
Las ventanas exploratorias fueron 4 s de warm-up, 12 s de medición y 4 s
de cooldown con una condición térmica de inicio.
[Evidencia cruda y resumen](../../results/raw/piloto/edge-a-20261127/) ·
[Configuración del piloto](../../runner/piloto/base.yaml)

## Resultados

Las **48 corridas** produjeron respuestas válidas. No se registraron OOM,
reinicios ni avisos del firmware. La temperatura inicial estuvo entre
39,2 y 45,1 °C. El máximo medido fue 49,9 °C y el mínimo de memoria
disponible fue 256,7 MB. En 46 corridas la traza de enfriamiento alcanzó
tres muestras consecutivas en la banda inicial dentro de 3,6 s. Las
otras dos carecieron de tres muestras interiores que lo confirmaran
durante el cooldown de 4 s. El control inicial sí pasó en las 48.

El muestreador consumió entre 2,45 % y 3,46 % de un núcleo, incluidos
sus procesos hijo ya terminados, y su RSS máximo fue 7 064 KiB. Esto mide
su costo directo bajo carga. La prueba carece de una comparación de
latencia con y sin muestreador.
[Resumen de las 16 celdas](../../results/raw/piloto/edge-a-20261127/resumen.json)

## Opciones

| Opción | Consecuencia |
|---|---|
| Medir 12 s en todas las celdas | Permite comprobar el runner y la estabilidad a corto plazo. En la celda más lenta solo se observaron cinco respuestas por corrida. Su P99 coincide con el máximo. |
| Ampliar todas las celdas a la duración de la más lenta | Da tiempo para más observaciones en todos los casos, con mayor costo de ejecución y mayor exposición a acumulación térmica. |
| Fijar una duración por tamaño y consulta, compartida por ambos motores y todas las concurrencias de esa condición | Da más tiempo a Q1 de mayor tamaño y conserva la duración al comparar motores o concurrencias para un mismo tamaño y consulta. |

## Decisión

1. Empezar la matriz por las combinaciones probadas. Usar 1 000 visitas con
   un cliente y 50 000 con 1, 2 y 5 clientes, aumentando la concurrencia
   después de comprobar estabilidad. Con dos motores, dos consultas y cinco
   repeticiones válidas por celda son **80 corridas válidas en Raspberry A**.
   Los demás tamaños y las otras concurrencias del tamaño mínimo conservan
   su condición de candidatos. Calibrarlos antes de añadirlos a la matriz.
2. Usar **12 s de warm-up**, **5 s de cooldown mínimo** y tres lecturas
   consecutivas del SoC a **46 °C o menos** antes de iniciar otra repetición.
   Conservar el plazo de 90 s de espera de la condición térmica. Dejar la Pi
   encendida. Registrar el tiempo efectivo de cada fase y la condición
   inicial. El calentamiento de 4 s dio pocas respuestas en Q1 de 50 000
   visitas, por lo que conviene ampliar esa fase y conservar su traza.
3. Empezar con las siguientes ventanas de medición. El objetivo operativo
   es llegar al menos a 100 respuestas por repetición para interpretar P99.
   Con 100 respuestas hay una observación por encima de ese percentil
   con rango más cercano. Su precisión depende de la variación entre
   repeticiones. Registrar siempre el número de respuestas. Si faltan
   muestras, informar que el percentil tiene soporte limitado y revisar
   la ventana común para esa condición.
4. Mantener los criterios de parada del runner. Interrumpir a **70 °C**,
   ante avisos de bajo voltaje o limitación, OOM, reinicio inesperado,
   pérdida de conexión o falta de integridad de las respuestas. Conservar
   los datos parciales y la causa. Para las corridas ampliadas, comprobar
   que la primera repetición de cada condición se mantenga operativa
   durante toda la ventana antes de seguir. Mantener desactivado el
   intercambio en Raspberry A para reproducir el montaje del piloto.
   La política general de A-03 y el alcance
   de la comparación con Raspberry B siguen pendientes.

| Dataset | Consulta | Medición propuesta |
|---:|---|---:|
| 1 000 | Q1 y Q2 | 20 s |
| 50 000 | Q1 | 300 s |
| 50 000 | Q2 | 30 s |

Con la menor tasa observada de Q1 en 50 000 visitas, alrededor de
0,408 consultas/s, completar 100 respuestas requeriría unos 245 s.
Para Q2 de 50 000, la menor tasa fue de 4,06 consultas/s y da unos 25 s
para 100 respuestas. En el tamaño mínimo, la menor tasa fue de 18,39
consultas/s y la ventana de 20 s deja margen de observación.
Los 300 s son una ventana propuesta con margen. Las ventanas ampliadas
se obtuvieron por extrapolación desde las corridas exploratorias de
12 s. El piloto de Raspberry A no prueba el comportamiento térmico
en esas ventanas ni permite extrapolar a Raspberry B. Tampoco se
registró temperatura ambiente en esta sesión.

Las ventanas medidas para 80 corridas suman 10 300 s (2 h 52 min).
Con el warm-up y cooldown propuestos y el costo de preparación
observado, estimamos unas 3,5–4 h para esas celdas en Raspberry A.
La estabilización térmica adicional, el cambio de motores, las cargas
y los reintentos pueden ampliar ese tiempo.
