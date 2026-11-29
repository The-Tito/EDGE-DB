# Matriz final de Raspberry A

La campaña comenzó desde cero después de retirar el montaje anterior,
reiniciar la Raspberry y verificar el arranque por USB. Se usó un nuevo
directorio de datos del motor, una nueva carga del NDJSON verificado y
una salida independiente para cada intento. El identificador de arranque,
la temperatura y el estado del firmware iniciales se conservan en el
[registro de preparación](mongo-preflight.txt).

Las 80 repeticiones previstas se cuentan exclusivamente desde este directorio.
La campaña inicial se conserva en el [archivo de corridas descartadas](../../../descartadas/edge-a-20261127/README.md).
Las ventanas y los controles por celda están fijados en
[la configuración final](../../../../runner/final.yaml).
