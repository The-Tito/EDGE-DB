# Hardware

Inventario del material del experimento: tarjetas, microSD, alimentación, conexión y medición
(playbook §2, §8 Fase 0 y §14). Tareas: paso 1.0 (material) y T-03 (inventario).

## Resumen por tarjeta

| Elemento | Raspberry A | Raspberry B |
|---|---|---|
| Dispositivo | Pi Zero 2 WH (GPIO soldado), disponible desde 2026-11-19 (HW-01) | Sin información |
| Condición térmica | Con disipador: carcasa metálica con almohadilla térmica y placa de cobre, con tornillos (HW-02) | Sin disipador |
| microSD | ADATA microSDHC 32 GB, UHS-I, Class 10, V10, A1. Capacidad detectada de 31.27 GB. Código de producto `471321846192` (HW-03). [Prueba de E/S en la Pi](inventario.md#prueba-de-es-en-raspberry-a-paso-21) | Pendiente (debe ser idéntica a la de A, S6) |
| Sistema operativo | Se decide en la etapa 1 (A-02) | Pendiente |
| Alimentación | Cable USB-A a micro-USB genérico (HW-04) y cable con interruptor (HW-05); **sin fuente**: se analiza en la etapa 2 (A-04) | Pendiente |

El detalle de cada pieza (qué es, especificaciones, para qué sirve en el experimento y su foto) está en
[`inventario.md`](inventario.md).

## Acceso a Raspberry A

Desde la Mac conectada al hotspot del experimento, `ssh edge-a` entra como `edge` con la llave
dedicada y verifica la identidad de la Raspberry con el registro local de claves de host. Para
comprobar el acceso, `ssh edge-a hostname` debe devolver `edge-a` y `ssh edge-a 'sudo -n id -u'`
debe devolver `0`.

Si el hotspot asigna otra IP, consultar `ip -4 -br addr show wlan0` desde la consola de la Pi
(mini-HDMI y teclado por OTG en el micro-USB **USB**) o localizarla desde la Mac en la red del hotspot.
Actualizar `HostName` en el bloque `Host edge-a` de `~/.ssh/config` y conservar `HostKeyAlias`, que
identifica la clave de host ya verificada. Si cambia la clave de la Pi, comprobar su huella desde
la consola antes de actualizar el registro local.

## Fotos

1. **Entrada (local, no se sube):** el alumno deja las fotos originales en `hardware/fotos/entrada/`,
   ignorada por `.gitignore`, porque pueden incluir tickets, datos personales o la ubicación GPS que el
   celular guarda dentro del archivo (EXIF).
2. **Revisión:** se identifica cada pieza y se anotan sus especificaciones en `inventario.md`.
3. **Copias que se suben** a `hardware/fotos/`: solo el hardware, recortadas, en JPEG de menos de 500 KB
   (límite de pre-commit) y **sin metadatos**, con
   `swift hardware/limpiar_foto.swift <entrada> <salida.jpg> [x y ancho alto]` (recorte en fracciones).
   `sips` no sirve para esto: conserva el EXIF con la ubicación. Nombre: `<pieza>[-<vista>].jpg` (por ejemplo,
   `pi-zero-2w-a-frente.jpg`, `microsd-a-empaque-reverso.jpg`).

## Inventario automático

[`inventario.sh`](inventario.sh) se ejecuta en la Raspberry con Bash y Perl base. Reúne el SO, kernel,
CPU, RAM, swap/zram, identificación de la placa y de la microSD, firmware y estado de Wi-Fi. Desde la
Mac, los dos formatos se pueden consultar por SSH.

```sh
ssh edge-a 'sudo -n bash -s -- --json' < hardware/inventario.sh
ssh edge-a 'sudo -n bash -s -- --texto' < hardware/inventario.sh
```

Las capturas de Raspberry A están en [`edge-a.json`](edge-a.json) y [`edge-a.txt`](edge-a.txt). Cada
invocación lee el estado actual de la Pi. Los campos opcionales ausentes aparecen como `null` en JSON
y como `no disponible` en texto. La tensión registrada es la del núcleo. La estabilidad de la
alimentación se comprobará en A-04.
