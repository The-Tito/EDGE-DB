# Fase 0 · Raspberry A por Ethernet USB

La captura mide el reposo del montaje que se usará en el piloto, con DietPi 10.9.3,
swap desactivado (D-41), un muestreador a 1 Hz en tmpfs (D-42) y el cable directo desde
la Mac (D-43). La Pi conserva su configuración de Wi-Fi para recuperación, pero el
enlace `wlan0` estaba abajo durante la prueba. Se midieron RTT y desfase por el mismo
USB antes de iniciar. El journal registra la sincronización NTP del arranque.

La temperatura del SoC se lee en cada muestra. La temperatura ambiente se registra
como dato faltante porque no se dispone de instrumento. La condición térmica corresponde
a Raspberry A con carcasa metálica disipadora. No se midió consumo eléctrico (DV-02).

## Cómo verificar

Desde la raíz de esta rama, generar el resumen desde el CSV de la Pi.

```sh
python3 telemetry/resumir-fase0.py results/raw/fase0/edge-a-usb-20261126/muestras.csv
```

La duración se obtiene de `/proc/uptime` entre la primera y la última muestra. Así los
ajustes del reloj de pared no cambian la duración del reposo. Se conserva el desfase en
`meta.json` y los intercambios en `reloj-antes.csv`. En el piloto, medir el desfase por
USB antes de empezar incluso si hay registro de NTP. Los tiempos de consultas se
calculan con el reloj monotónico de la Mac.

El muestreador procede de la rama `feature/T-08-telemetria`. Se comprobó su SHA-256
en la Pi y la Mac. Se pidieron 602 muestras para cubrir al menos 600 s entre los
extremos, dado que la primera fila requiere un intervalo de CPU anterior. La captura
se transfiere por `edge-a-usb`, se verifica el SHA-256 de las muestras y, una vez
confirmada la copia, se retira el directorio temporal de la Pi.

## Resultado del 26 de noviembre de 2026

Se verificaron 602 muestras que abarcan 601.01 s. El intervalo mediano fue 1.00 s y la
CPU total ocupada promedió 0.853 %. La memoria disponible tuvo una mediana de 401.93 MiB
y un mínimo de 331.20 MiB. La temperatura del SoC estuvo entre 36.48 y 40.24 °C.
Todas las lecturas de throttling fueron 0x0. El contador OOM no aumentó y la lectura del
journal del kernel no devolvió eventos OOM. Al terminar, `wlan0` seguía abajo.
[Captura, hashes y resumen](../results/raw/fase0/edge-a-usb-20261126/).
