# Resultados

Todo lo de esta carpeta lo escriben los scripts; nada se edita a mano.

| Carpeta | Contenido |
|---|---|
| `raw/` | Datos crudos por corrida (`<run_id>/`: latencias, telemetría, logs, `meta.json`) y el CSV de mediciones |
| `processed/` | Consolidados por celda (mediana, IQR, n válidas, fallidas) |
| `figures/` | Gráficas generadas |
| `entorno_prueba/` | Ensayos en Docker o QEMU. **No son resultados del experimento** |

## Consolidar la matriz final de Raspberry A

Desde la raíz del repo, indicar la carpeta de la campaña vigente de forma
explícita. El consolidador exige las 80 válidas por defecto. La opción
`--parcial` permite verificar el avance sin certificar el cierre. Para cada
celda conserva los ID de los intentos y las causas registradas. Calcula la
mediana y el rango intercuartílico con cuartiles inclusivos e identifica
las repeticiones con menos de 100 respuestas para interpretar P99.

```sh
python -m runner.consolidar results/raw/matriz/edge-a-20261127-v2 \
  > results/processed/edge-a-20261127-v2.json
python -m runner.graficar results/processed/edge-a-20261127-v2.json \
  results/figures/edge-a-20261127-v2
```

El CSV único de mediciones (playbook §12.1) reúne las 80 corridas con las 35 columnas de §12.2. Se
genera desde los `matriz.csv` de la campaña:

```sh
python -m runner.exportar_csv results/raw/matriz/edge-a-20261127-v2 \
  > results/processed/edge-a-20261127-v2.csv
```

Para generar los PDF instalar las dependencias de `runner/requirements.txt`
y `runner/requirements-figuras.txt` en el entorno de análisis.
