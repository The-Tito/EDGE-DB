# Reporte

Reporte en LaTeX y PDF con análisis exploratorio, descriptivo y diagnóstico. Tablas y figuras generadas
desde `results/`. Tarea T-11.

[Anexo de capacidad de Raspberry A](anexo-capacidad.md)

[Ensayo de presión de memoria con volumen y concurrencia altos](prueba-presion-memoria.md)

[Ensayo de agotamiento de RAM con carga sintética](oom-sintetico.md)

[Calibración de una agregación de alta cardinalidad](oom-mongodb.md)

[Ensayo comparativo de presión de memoria](oom-comparativo.md)

[Búsqueda de OOM en MongoDB con captura del kernel](oom-mongodb-verificado.md)

## Reporte V1 para revisión

Desde la raíz, con Python 3.13, Tectonic y las dependencias de
`runner/requirements.txt` y `runner/requirements-figuras.txt` instaladas:

```sh
python -m report.generar
(cd report && tectonic --keep-logs main.tex)
```

El generador consolida la matriz física, comprueba la cobertura de los
archivos de latencias y produce tablas y figuras en `report/generados/`.
El PDF queda en `report/main.pdf`. La regla de selección de las trazas
térmicas y sus identificadores se muestran en el reporte.
