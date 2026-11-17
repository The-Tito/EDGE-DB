---
name: factibilidad-motor
description: Ejecuta y documenta la fase de factibilidad de un motor (MongoDB o PostgreSQL) en la Raspberry Pi o en la Pi simulada, siguiendo el playbook §7 y §8 Fase 1. Úsala cuando el usuario pida instalar, probar o cambiar de motor, o verificar que no quedaron restos del motor anterior.
---

# Factibilidad de un motor

Objetivo: saber si el motor se instala y opera en el dispositivo, con qué versión y configuración, y
cuánta memoria usa en reposo y bajo consulta. **Un motor no viable es un resultado**: se documenta y no se
sustituye en silencio (playbook §7).

## Antes de empezar

1. Identifica el destino: `edge-a`, `edge-b` o la Pi simulada. Si es la simulada, todo lo medido va a
   `results/entorno_prueba/` y no es un resultado.
2. Verifica que **el otro motor no esté instalado ni activo** (`provision/<otro>/verificar_limpieza.sh`).
   Si quedan restos, detente y avisa.
3. Confirma con el usuario la versión e instalación a usar si hay más de una opción (en MongoDB, ver la
   tabla de factibilidad previa de QEMU en `protocol/`). No elijas tú una versión distinta a la acordada.

## Pasos (playbook §7)

1. Registrar arquitectura, SO, kernel y versiones (`hardware/inventario.sh`).
2. Instalar (`provision/<motor>/instalar.sh`) y aplicar la configuración versionada
   (`provision/<motor>/configurar.sh`). Anotar método de instalación y versión exacta.
3. Prueba de humo: iniciar, insertar, consultar, reiniciar el servicio, verificar persistencia, apagar.
4. Memoria basal (motor en reposo, 2 a 5 min con el muestreador) y bajo una consulta Q1 y una Q2 con el
   tamaño más pequeño.
5. Exportar resultados, logs y configuración a la Mac (`results/raw/factibilidad/<motor>/<fecha>/`).
6. Detener el servicio; si corresponde, desinstalar y borrar solo los artefactos temporales definidos.
7. Verificar que no quedan procesos, servicios, puertos ni paquetes del motor.

## Registro

- Agregar una fila a `protocol/factibilidad.md`: dispositivo, motor, versión, método, ¿instala?,
  ¿opera?, memoria basal, memoria bajo consulta, incidencias, evidencia.
- Entrada en `protocol/bitacora.md`.
- Si falla: guardar el error exacto (por ejemplo, *Illegal instruction*), qué se intentó y la decisión
  que tomó el usuario.
