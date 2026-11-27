# Etapa 2 · Hardware y Fase 0

> Plan aprobado por el alumno el 2026-11-26 (D-18). Pasos 2.1–2.6 del [plan de implementación](../plan-implementacion.md).
> Tareas T-03 y T-08. Decisiones A-04 (conexión, alimentación y reloj) y A-05 (telemetría).

## Objetivo

Dejar un inventario verificable de la Raspberry A, comprobar una forma estable de alimentarla y
recuperar sus datos desde la Mac, y medir al menos 10 minutos de reposo con el muestreador que se usará
durante las corridas. El inventario y la línea base corresponden a la Fase 0 del playbook (§8–11).

## Punto de partida

- Raspberry A con carcasa disipadora y microSD ADATA de 32 GB. El [inventario físico](../../hardware/inventario.md)
  recoge las fotos, el cable con datos y el adaptador de la Mac. Falta contrastar los datos con la tarjeta.
- DietPi 10.9.3 arm64 (ADR-005). `edge-a` ya responde por llave en el hotspot con la cuenta `edge`.
- La [línea base del SO](../../protocol/sistema-operativo.md#8-ajustes-propuestos-para-dietpi-paso-15-a-03)
  dejó 405 MiB de memoria disponible en la mediana de un arranque sin intercambio. D-41 mantiene esa
  condición para la caracterización inicial. A-03 y S2 quedan abiertos hasta obtener evidencia bajo carga.
- Raspberry B, instrumento de temperatura ambiente y medidor USB pendientes. A puede caracterizarse
  por separado. El alcance de la comparación térmica depende de S3, S4, S6 y A-12. M5 sigue excluida (DV-02).

## Plan por paso

| Paso | Qué se hará y por qué | Cómo se verifica |
|---|---|---|
| 2.1 · Inventario físico | Completar los datos de las fotos, del disipador, de la microSD, de la Mac y de la cadena de alimentación. Medir lectura y escritura secuencial y aleatoria en un archivo de prueba con parámetros fijos. Distinguir la capacidad que ve el sistema de la capacidad validada con escritura de toda la tarjeta. | Inventario con fuentes, capacidad detectada y resultados de E/S. Para una prueba de capacidad completa, preparar primero un respaldo verificable del sistema instalado. |
| 2.2 · Acceso | Dar a la Mac un alias `ssh edge-a` con la llave y la verificación de identidad de la Pi. Mantener documentada la recuperación por Wi-Fi o consola si cambia la IP. | `ssh edge-a hostname` devuelve `edge-a` sin pedir contraseña y se verifica el acceso operativo con `sudo`. |
| 2.3 · Inventario automático | Crear `hardware/inventario.sh` para recoger la versión del SO y del kernel, CPU, memoria, intercambio, microSD, red, firmware y lecturas de `vcgencmd`. | La Pi genera texto y JSON válidos para `hardware/edge-a.json`. El resultado se guarda en la Mac sin secretos. |
| 2.4 · Telemetría (A-05) | Empezar con un muestreador ligero a 1 Hz, como propone T-08. Compararlo con `vmstat` o `sar` por cobertura, dependencias y costo. Mantener las muestras en `tmpfs` y exportarlas a la Mac. | Series de CPU, RAM, RSS del motor cuando exista, I/O, temperatura, frecuencia y flags. Comparar CPU y RSS con y sin muestreador en la misma Pi. Documentar el método y su costo. |
| 2.5 · Conexión, alimentación y reloj (A-04) | Comparar el hotspot con Ethernet por USB para SSH y transferencia. Cuando sea posible, mantener constante la alimentación al comparar el enlace. Verificar aparte el montaje que combina datos y alimentación desde la Mac en el micro-USB **USB** de la Pi. Conservar el hotspot como acceso de recuperación durante la prueba. | Registrar RTT, jitter, pérdidas, verificación de la copia y desfase de reloj. Comparar `get_throttled` antes, durante y después de una prueba de carga controlada. Identificar el puerto, el cable y el adaptador usados. |
| 2.6 · Fase 0 | Capturar al menos 10 min de reposo con la configuración de la Pi, el enlace y el muestreador elegidos. Registrar temperatura ambiente si hay instrumento y documentar el dato faltante si sigue pendiente. | Captura completa en `results/raw/fase0/`, con condiciones iniciales, versión, estado de swap, temperatura del SoC y flags. Repetir la línea base de la matriz si el piloto cambia la política de intercambio. |

## Criterios de cierre

- Inventario físico y automático de Raspberry A con pruebas de microSD y acceso desde la Mac.
- A-04 y A-05 documentadas con evidencia de conectividad, alimentación, sincronización y costo del muestreador.
- Línea base de Fase 0 copiada y comprobada en la Mac. Disponibilidad de Raspberry B y temperatura
  ambiente registradas con su alcance en las comparaciones.
- Revisión del alumno por paso. Registrar los cierres en la bitácora y el grafo.
