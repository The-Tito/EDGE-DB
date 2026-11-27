# Costo del muestreo en Raspberry A · A-05

El paso 2.4 prueba si la Pi puede registrar a 1 Hz las variables del playbook (§9–10) y estima
cuánto añade el observador al reposo. En DietPi están disponibles vmstat (procps-ng 4.0.4), Bash,
Perl base y vcgencmd. vmstat ofrece CPU agregada, memoria y E/S, pero se necesitan otras fuentes para
la temperatura, frecuencia ARM, flags del firmware y RSS del motor. Se ensayó un proceso persistente
en Perl que lee procfs y sysfs y ejecuta dos consultas de firmware por muestra. El reloj de
`/proc/uptime` fija los plazos a intervalos de un segundo para evitar acumular el tiempo de lectura.

## Prueba

En la Pi real, sin motor y con swap desactivado, se usó el mismo directorio privado de
`/dev/shm` (tmpfs) para cuatro ventanas consecutivas de unos 30 s cada una. El orden fue reposo,
vmstat a 1 Hz, muestreador a 1 Hz y reposo. La observación externa lee el total de ticks de CPU
de los cuatro núcleos al inicio y fin de cada ventana. Calculamos el porcentaje ocupado como
100 × (ticks totales − idle − iowait) / ticks totales, con diferencias entre ambos extremos.
Durante las dos ventanas activas se lee además VmRSS del proceso principal con awk. La mediana
omite los dos extremos para evitar incluir el arranque o salida del proceso. Los auxiliares
transitorios de firmware contribuyen a la CPU global y su RSS queda fuera de esta medición.
La diferencia de CPU incluye actividad de fondo y el costo de observar VmRSS.

Para repetir en Raspberry A, copiar ambos scripts de shell a un directorio privado nuevo en
`/dev/shm`, entrar en él y ejecutar `sudo -n bash comparar-costo.sh 30`. Exportar costo.csv,
muestras.csv, vmstat.txt y oom.txt a la Mac antes de reiniciar. Para recalcular desde la raíz
de esta rama en la Mac, ejecutar

```sh
python3 telemetry/resumir-costo.py results/raw/analisis/telemetria/edge-a-20261126
```

## Resultado del 26 de noviembre de 2026

| Ventana | CPU ocupada, cuatro núcleos | RSS mediana del proceso principal |
|---|---:|---:|
| Reposo previo | 0.141 % | Sin proceso |
| vmstat | 0.419 % | 2368 KiB |
| Muestreador | 0.814 % | 5504 KiB |
| Reposo posterior | 0.149 % | Sin proceso |

El muestreador añadió aproximadamente 0.67 puntos porcentuales sobre la media de los dos reposos
y su proceso principal ocupó 5.38 MiB. Sus 31 filas tuvieron intervalos de 0.99 a 1.01 s
(mediana 1.00 s). Todas registraron flags 0x0 y contador OOM en cero. La lectura de RSS del motor
queda pendiente para la primera corrida con motor. Esta comparación corta caracteriza el reposo de A
en esta sesión. El piloto permitirá observar el costo y la regularidad bajo carga.

D-42 adopta el muestreador a 1 Hz para Fase 0 y piloto, tras la revisión del alumno. [Evidencia cruda y hashes](../results/raw/analisis/telemetria/edge-a-20261126/).
