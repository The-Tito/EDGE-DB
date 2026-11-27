# Dataset de visitas

El generador implementa [ADR-001](../protocol/decisiones/ADR-001-dataset-visitas.md)
y [ADR-008](../protocol/decisiones/ADR-008-subconjuntos-visitas.md). Ejecútalo en
la Mac con Python 3.13.2, la versión usada para los manifiestos de referencia.

```sh
python3 dataset/generador.py
python3 dataset/generador.py --tamano 10000 --salida /tmp/edge-db-selectivo
```

Sin opciones se generan los cinco tamaños con semilla `20261127`. Cada tamaño
queda en `dataset/data/visitas-<tamaño>/` con `visitas.ndjson` y
`manifiesto.json`. La opción `--tamano` puede repetirse. El archivo de datos
es el mismo si se exporta solo ese tamaño o los cinco niveles. Para usar
otra semilla, indica `--semilla` y una salida distinta. Si ya existe un
resultado idéntico se conserva. Ante un resultado distinto, el generador
termina con error y conserva el archivo existente.

## Esquema y supuestos sintéticos

- Cada visita tiene un `_id` entero, `paciente_id`, fecha ISO UTC y estado
  `abierta` o `cerrada`. El generador asigna una probabilidad del 75 % al estado cerrado. Las fechas abarcan 2023–2026 y cada paciente
  tiene entre una y cinco visitas en días distintos.
- `estudios[].mediciones.presion` conserva el anidamiento del esquema.
  `resumen` incluye altura en centímetros, peso en kilogramos e IMC
  redondeado a una cifra decimal. La altura se mantiene por paciente.
- `medicamentos[]` contiene de cero a seis elementos con media esperada de
  tres. Los códigos `M01` a `M12`, las dosis, las duraciones y el resto de
  las distribuciones se eligieron para los datos sintéticos del experimento.
  Las distribuciones carecen de interpretación clínica.

Los [manifiestos de referencia](manifiestos/) se versionan. Los archivos de
visitas quedan fuera de Git. El conteo de Q1 usa `duracion_dias >= 60` y los
grupos año UTC y medicamento. El conteo de Q2 usa visitas cerradas en 2026
UTC antes del Top-1000. Los bytes de estos manifiestos corresponden al NDJSON.
[Medición del tamaño almacenado por motor](../results/raw/validacion/dataset-edge-a-20261127/#tamaño-almacenado)

## Verificación

```sh
repeticion=$(mktemp -d)
python3 dataset/generador.py --salida "$repeticion"
for tamano in 1000 5000 10000 25000 50000; do
  cmp "dataset/data/visitas-$tamano/visitas.ndjson" "$repeticion/visitas-$tamano/visitas.ndjson" || exit 1
  cmp "dataset/manifiestos/visitas-$tamano.json" "$repeticion/visitas-$tamano/manifiesto.json" || exit 1
done
```

Los cinco pares deben coincidir byte por byte. El tamaño menor es un prefijo
del siguiente y conserva las visitas completas de sus pacientes.
