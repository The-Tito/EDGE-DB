# Conexión, alimentación y reloj de Raspberry A · A-04

Comparación del hotspot con Ethernet por USB (D-29). En las pruebas realizadas, la alimentación
confirmada por el alumno pasó de la Mac al adaptador USB-C a USB-A, luego al cable USB-A a
micro-USB, al cortacorriente en línea HW-05 y al puerto USB de la Pi, cerca del mini-HDMI. El hotspot permite conservar el acceso de recuperación.

## Método

- RTT por ICMP desde la Mac a la Pi. Se enviaron 40 pings a intervalos de 0.25 s. El jitter
  se calculó como la media de las diferencias absolutas entre RTT consecutivos recibidos.
- Copia de 4 MiB Mac–Pi–Mac por SSH con un archivo temporal en tmpfs y verificación SHA-256.
- Reloj de la Pi mediante 20 intercambios en una sesión SSH. En el intercambio más rápido se
  resta a la hora de la Pi el punto medio entre envío y recepción en la Mac. Las cotas se
  obtienen restando ambos extremos a la hora de la Pi y suponen relojes sin salto en ese intervalo.
- Durante una carga de aproximadamente 12 s con dos procesos de cálculo SHA-256 que descartan
  su salida, se registraron temperatura y flags antes, durante y después. La prueba se detiene
  si aparecen flags o la temperatura llega a 60 °C. Ese límite pertenece solo a esta comprobación.

## Primera comprobación por hotspot

La Mac usó en0 y la Pi wlan0. Se recibieron 40 de 40 pings. El RTT mínimo, medio y máximo fue
5.451, 12.802 y 40.720 ms. El jitter fue 8.791 ms. Coincidieron los tres hashes de la copia.
La Pi adelantó 37.94 ms a la Mac, con cotas de 32.70 a 43.18 ms en ese intercambio.
DietPi tiene `CONFIG_NTP_MODE=2` (arranque y diario). El journal mostró que timesyncd
sincronizó a las 21:21:16 y después terminó ese ciclo.
[Modos de sincronización de DietPi](https://dietpi.com/docs/install/).

La carga breve produjo 14 lecturas con flags `0x0`. El firmware registró las lecturas del
montaje alimentado por la Mac. El resultado corresponde a esta duración y carga de CPU.

## Estado de Ethernet por USB

Se respaldó el archivo de arranque en `/root/edge-a04-config.txt.antes` y se probó el
overlay dwc2. Con el overlay solo, el kernel también registró un controlador en modo host.
Se fijó `dtoverlay=dwc2,dr_mode=peripheral`, se reinició la Pi y se cargó `g_ether`
en la sesión actual. Volvió a funcionar `ssh edge-a` por hotspot. La interfaz `usb0`
mostró DOWN y el controlador USB informó `not attached`, incluso tras reconectar por
software. La Mac no enumeró el dispositivo y el alumno no vio una solicitud para permitirlo.
El alumno confirmó después que el cortacorriente HW-05 estaba en línea. Su paso de datos
queda por verificar. La primera prueba física propuesta es retirarlo con la Pi apagada y probar
con el mismo cable y adaptador. Así se cambia una sola pieza. El módulo se cargó manualmente
para la prueba. [Nota técnica de Raspberry Pi sobre OTG](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009276-WP-1-Using-OTG-mode-on-Raspberry-Pi-SBCs).

La segunda lectura, tras el reinicio y otra sincronización NTP, estimó que la Pi estaba
30.84 ms detrás de la Mac (entre 24.64 y 37.04 ms detrás). Conviene volver a medir antes
de cada corrida y usar el reloj monotónico de la Mac para duraciones del cliente.
Para auditar la lectura por hotspot se puede ejecutar `python3 telemetry/red.py edge-a`
y comprobar que devuelve 20 filas. [Datos crudos](../results/raw/analisis/conexion/edge-a-20261126/).

## Prueba sin el cortacorriente

El alumno conectó el mismo cable directamente al puerto USB de la Pi tras el apagado.
Por hotspot se cargó `g_ether` y se levantó `usb0`. La primera consulta devolvió
`not attached`. En la siguiente comprobación, el controlador pasó a `configured` a
velocidad USB high-speed y macOS enumeró el dispositivo como RNDIS/Ethernet Gadget en
`en10`. SSH confirmó la ruta por `usb0`. La única pieza física retirada fue HW-05.

Se compararon ambos enlaces en el mismo arranque y con el cable directo. Los pings
usaron IPv6 de enlace local en ambos casos. El ámbito de la dirección fijó el enlace
(`en0` o `en10` en esta Mac), y la sesión SSH del lado de la Pi confirmó la interfaz
(`wlan0` o `usb0`). La copia y el reloj se midieron por el mismo enlace que el ping.

| Enlace | RTT mín. / medio / máx. (ms) | Jitter (ms) | Pérdida | Copia de 4 MiB | Desfase Pi menos Mac (ms) |
|---|---:|---:|---:|---|---:|
| Hotspot | 4.520 / 15.239 / 71.583 | 14.488 | 0/40 | SHA-256 coincide | +34.21 |
| Ethernet USB | 0.527 / 0.882 / 1.143 | 0.156 | 0/40 | SHA-256 coincide | +33.83 |

Con Ethernet USB y el cable directo, las 14 lecturas antes, durante y después de la
carga breve dieron `0x0`. El SoC estuvo entre 39.17 y 41.32 °C. Se propone usar USB
directo para Fase 0, con el hotspot para recuperación. El ensayo breve comprueba el
montaje durante esa carga. El piloto permitirá verificar la alimentación durante
carga de base de datos.

Tras reiniciar la Pi se carga `g_ether` manualmente con
`ssh edge-a 'sudo -n modprobe g_ether && sudo -n ip link set usb0 up'`.
La Mac muestra la interfaz en `networksetup -listallhardwareports` y la Pi su dirección
con `ip -6 addr show usb0 scope link`. Para auditar el reloj por USB, ejecutar
`python3 telemetry/red.py edge-a --direccion DIRECCION_PI%INTERFAZ_MAC`. El cualificador
de interfaz se agrega a la dirección IPv6 sin prefijo de red.
[Mediciones con el montaje directo](../results/raw/analisis/conexion/edge-a-20261126/directo/).

## Acceso operativo sin hotspot · D-43

El servicio `edge-a-usb.service` carga `g_ether` durante el arranque y conserva las
direcciones MAC de ambos extremos, medidas durante la prueba. Con el overlay de arranque
`dtoverlay=dwc2,dr_mode=peripheral` y el cable directo se comprobó la reconexión por USB
tras un reinicio. El servicio se instala en `/etc/systemd/system/` y se habilita con
`sudo systemctl enable edge-a-usb.service`.

La Mac usa el alias `edge-a-usb` con la misma llave SSH y verificación de identidad de
la Pi. El alias apunta a la IPv6 de enlace local de `usb0`, con el ámbito `en10` de esta
Mac. Si macOS asigna otro nombre a la interfaz, se comprueba con
`networksetup -listallhardwareports` y se sustituye el ámbito en `HostName`.
Se abrió una sesión nueva con `wlan0` abajo y se verificó la ruta `usb0`.
Para la Fase 0, el desfase se mide desde la Mac por USB con
`python3 telemetry/red.py edge-a-usb`.

## Recuperar Ethernet USB desde el hotspot

El 2026-11-27, `edge-a-usb` devolvía `No route to host` y macOS mostraba `en10`
inactiva. Por el hotspot se comprobó que `usb0` estaba arriba, el controlador USB
de la Pi figuraba como `configured` y Dropbear seguía activo. Se restableció el enlace
volviendo a cargar el módulo con el servicio existente.

Con el cable de datos conectado y acceso a `edge-a` por el hotspot, ejecutar desde la Mac:

```sh
ssh edge-a 'sudo -n modprobe -r g_ether && sudo -n systemctl restart edge-a-usb.service'
ifconfig en10
ssh -o BatchMode=yes -o ConnectTimeout=5 edge-a-usb 'hostname; printf "%s\n" "$SSH_CONNECTION"'
```

Tras la renegociación, macOS mostró el enlace activo, el alias devolvió `edge-a` y la
conexión usó las direcciones IPv6 de enlace local en `usb0`. Una transferencia de 64 MiB
sin compresión en cada sentido reprodujo el SHA-256 esperado.
