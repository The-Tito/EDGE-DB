# ADR-002 · Arquitectura de ejecución: un motor a la vez, nativo, con la carga y la telemetría desde la Mac

- **Estado:** aceptado (revisado y aprobado por el alumno el 2026-11-21)
- **Fecha:** 2026-11-21 (decisiones tomadas con el plan el 2026-11-16)
- **Decisiones:** D-05, D-06 · **Supuesto:** S2 · **Playbook:** §4, §7, §8, §10 · **Abiertas que toca:** A-04, A-05

## Contexto

La Raspberry Pi Zero 2 W tiene 4 núcleos Cortex-A53 y **512 MB de RAM** compartidos con la GPU. El playbook
fija tres condiciones sobre dónde corre cada cosa:

- §4 y §10: MongoDB y PostgreSQL **nunca** deben estar instalados o activos al mismo tiempo; el flujo es
  secuencial.
- §10: el generador de carga, la recolección de métricas y el almacenamiento de resultados corren en una
  **computadora externa**; la Raspberry se dedica al motor y a la carga. Si algo más corre en la tarjeta,
  se mide y se reporta su *overhead*.
- §7: entre un motor y otro hay que desinstalar, limpiar y verificar que no queden procesos ni servicios
  del anterior.

El antecedente corrió ambos motores en contenedores Docker con límites de cgroups en una computadora con
memoria de sobra. Esa arquitectura no se traslada a una tarjeta de 512 MB.

## Opciones consideradas

| Opción | A favor | En contra |
|---|---|---|
| **A. Motor nativo, uno a la vez; carga, telemetría y resultados en la Mac** | Cumple §4, §7 y §10. Toda la RAM libre queda para el motor. Lo medido es el motor, no una capa de virtualización | Hay que escribir scripts de instalación, desinstalación y verificación por motor. La red entre la Mac y la Pi entra en cada medición |
| B. Motores en Docker dentro de la Pi (como el antecedente) | Instalar y limpiar es trivial (borrar el contenedor) | El daemon de Docker y containerd ocupan memoria y CPU propias en una tarjeta que no tiene de sobra; se mediría el motor más el contenedor |
| C. Ambos motores instalados, solo uno activo | Cambiar de motor es rápido | Viola §4 y §10 («nunca instalados o activos»); quedan servicios, archivos y caché del otro motor |
| D. Cliente de carga dentro de la Pi | Sin latencia de red | Viola §10; el cliente compite por los mismos 4 núcleos y 512 MB que el motor medido |

## Decisión

**Opción A.** En la Pi solo corren el sistema operativo, **un** motor instalado de forma nativa con el
gestor de paquetes o el binario oficial, y un muestreador mínimo de telemetría. Todo lo demás corre en la
Mac: el generador de carga, el runner que orquesta las corridas, la telemetría externa y los resultados.

Secuencia por motor (playbook §7): instalar → verificar → medir → exportar a la Mac → detener → desinstalar →
limpiar solo los artefactos definidos → **verificar que no queda nada** → instalar el otro motor.

## Consecuencias

- **Aprovisionamiento por scripts** en `provision/`: instalar, desinstalar y verificar cada motor (T-04).
  La verificación de limpieza (sin procesos, servicios, puertos ni directorios de datos del motor
  anterior) es un paso obligatorio, con su salida guardada como evidencia.
- **La red entra en la medición:** la latencia Mac–Pi y la sincronización de relojes se miden y se
  registran (A-04, playbook §10). El tipo de conexión (Wi-Fi o Ethernet por USB) se decide en la etapa 2.
- **El muestreador en la Pi tiene costo:** su frecuencia, herramientas y *overhead* se deciden y se miden
  en la etapa 2 (A-05). No se usan cAdvisor ni Prometheus del antecedente (§10).
- **Sin Docker en la Pi.** Si algún paso en la Mac usa Docker, sus cifras no son resultados (ADR-003).
- **S2** (512 MB alcanzan para SO + motor + carga) se verifica con esta arquitectura: memoria basal del SO
  (etapa 1), del motor en reposo y bajo consulta (etapa 3).
