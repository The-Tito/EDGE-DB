# Extra de capacidad · Raspberry A

Campaña independiente de la matriz principal. Se aplica el protocolo del
[plan de capacidad](../../../../context/etapas/extra-capacidad.md). Los bloques
exploratorios comienzan con un cliente, Q1 de 300 s y Q2 de 30 s. Se conservan
los intentos individuales y sus causas, incluidos los timeouts.

El generador produjo los prefijos de 50 000, 100 000, 200 000 y 400 000
visitas en la Mac. Para el control se cotejaron el hash del NDJSON y las dos
huellas de respuesta con las referencias de la etapa 4. El kernel de este
montaje carece de la interfaz `/proc/pressure`. Para interpretar la carga se
dispone de CPU, memoria disponible, RSS, I/O, temperatura y frecuencia
registrados por el mismo muestreador de la matriz.
