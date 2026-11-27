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
