# Interrupción y recuperación por USB

Prueba instrumental 5.2 con MongoDB 7.0.40 y Q1 de 1 000 visitas en
Raspberry A. Los clientes se ejecutaron en la Mac. La Pi se identificó
por SSH, se cargó el NDJSON verificado y se usó la referencia de 4.5.
[Procedimiento](../../../../runner/README.md)

Se cerró el túnel SSH de datos durante la primera medición. El intento
`20261127T181926Z-e267a78a` registró seis respuestas parciales y terminó
como `interrupted`. El coordinador siguió registrando el estado de la Pi
por su sesión independiente. Se volvió a abrir el túnel y se relanzó la
misma campaña. La repetición pendiente de un cliente se completó con
otro `run_id`. A continuación se completaron las de dos y cinco clientes.

Una tercera invocación conservó los cuatro intentos y dejó el CSV con
idéntico SHA-256. Se cotejaron la cabecera de 35 columnas, los hashes de
resultados, los percentiles y el throughput calculados a partir de las
latencias individuales. Los intentos completados registraron flags `0x0`.
La desinstalación quedó registrada en `limpieza.txt`.

Los casos de OOM, temperatura, avisos de voltaje y pérdida del canal de
telemetría se probaron localmente con entradas simuladas. Los valores
instrumentales de esta carpeta sirven para comprobar el runner.
