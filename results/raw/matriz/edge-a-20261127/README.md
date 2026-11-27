# Matriz final de Raspberry A

La campaña de 6.1 empezó por MongoDB 7.0.40, Q1 de 1 000 visitas y
un cliente. Se cotejaron los artefactos de instalación, se verificó
el montaje exclusivo y se generó un nuevo recibo de carga.
[Preflight](mongo-preflight.txt) · [Instalación](mongo-instalacion.txt) ·
[Recibo de carga](recibos/mongo-1000.json)

El runner guardó la primera repetición válida y salió con el código
de pausa. Se cotejaron su referencia y la huella del dataset, la
duración medida, los percentiles y el throughput desde las latencias,
las 20 muestras interiores y la ausencia de OOM, reinicios y flags.
[CSV de la celda](mongo/visitas-1000/q1/matriz.csv) ·
[Trazas y metadatos](mongo/visitas-1000/q1/20261127T193004Z-40807485/) ·
[Protocolo de reanudación](../../../../runner/README.md#matriz-final-en-raspberry-a-61)

## Reanudación después de desconectar la Raspberry

Antes de la desconexión se completaron las cinco repeticiones de Q1
y la primera de Q2 con 1 000 visitas. Las seis conservan sus trazas y el
mismo identificador de arranque. La desconexión fue entre corridas,
durante la pausa de Q2. El alumno informó aproximadamente una hora con
la Raspberry desconectada. Al reconectar se registró un nuevo arranque,
se levantó el mismo montaje de MongoDB y se comprobaron de nuevo las
huellas canónicas de Q1 y Q2 contra la carga persistida. Se conservan
las seis válidas y las siguientes usan el calentamiento y la condición
térmica del protocolo. El cambio de arranque queda visible en
`meta.json` para interpretar diferencias de caché o E/S.
[Preflight al retomar](mongo-preflight-reanudacion.txt) ·
[RTT y reloj al retomar](mongo-red-reanudacion.csv)
