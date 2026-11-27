# Telemetría

Muestreador ligero que corre en la Pi (CPU, memoria, I/O de la microSD, temperatura, frecuencia,
throttling), medición de su overhead, RTT y desfase de reloj, y energía con medidor USB (`energia/`)
si se dispone de uno. Tarea T-08.

En Raspberry A, `muestreador.sh N /dev/shm/salida.csv [postgres|mongod]` se ejecuta con
`sudo -n bash` para poder leer el firmware. El archivo debe ser nuevo y el destino debe ser tmpfs.
Elegir un directorio privado por corrida. El CSV de telemetría es una serie cruda auxiliar.
El CSV consolidado del playbook se construye en la Mac.

Las columnas CPU son porcentajes del intervalo anterior y excluyen idle e iowait de la parte ocupada.
Los contadores de E/S de mmcblk0 son acumulados en sectores de 512 bytes (usar diferencias entre filas).
`temp_mC` está en milésimas de grado Celsius. `arm_Hz` y `throttled` son lecturas del firmware.
`oom_kill` cuenta víctimas OOM desde el arranque. Un incremento requiere consultar el registro del
kernel. La suma RSS incluye las páginas compartidas en cada proceso que las mapea. El campo queda
vacío si se omite el motor o si no se encuentra ningún proceso con el nombre seleccionado.
Véanse el [método y el costo medido](overhead.md).

En el paso 5.2, el argumento `-` envía la serie por stdout al coordinador
en la Mac mientras se toman las muestras. El muestreador conserva el mismo
formato y la misma cadencia.

En el piloto, el cuarto argumento opcional `costo` añade
`sampler_cpu_s` y `sampler_rss_kib` a la serie auxiliar. El primero
acumula el tiempo de CPU del proceso y sus procesos hijo ya terminados. El segundo
mide el RSS de ese proceso. Los cambios en el contador entre muestras
permiten estimar su costo directo durante la ventana de carga.
