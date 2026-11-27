# Etapa 5 · Runner y piloto

> Plan aprobado por el alumno el 2026-11-27 e integrado en `develop` con el PR #33.
> Tareas T-08 y T-09. A-11 sigue abierta para los resultados del piloto.
> [Plan de implementación](../plan-implementacion.md#etapa-5--runner-y-piloto)

## Objetivo

Ejecutar las consultas desde la Mac por Ethernet USB, registrar tiempos y
recursos con el formato exigido por el playbook y validar la recuperación de
una corrida interrumpida. Usar el piloto de Raspberry A para decidir qué
tamaños y concurrencias pasan a la matriz y bajo qué condiciones se miden.

## Punto de partida

- Raspberry A ejecutó correctamente Q1 y Q2 en los dos motores, por separado,
  con los cinco tamaños candidatos. Hay un hash canónico de referencia por
  consulta y tamaño. Es evidencia de equivalencia funcional y sirve para validar
  el runner. Los límites bajo carga siguen pendientes.
  [Validación de la etapa 4](../../results/raw/validacion/dataset-edge-a-20261127/)
- La Pi tiene un muestreador de 1 Hz y un método de medición de RTT y reloj.
  Antes de la matriz deben verificarse la alimentación y el costo del
  muestreador bajo carga. El cliente, la validación y los archivos de corridas
  quedan en la Mac. [Telemetría](../../telemetry/README.md) ·
  [Montaje USB](../../telemetry/conexion.md#acceso-operativo-sin-hotspot--d-43)

## Apagado y estado de caché

El playbook v1.3 pide registrar la condición inicial y determinar los tiempos
de calentamiento, medición y enfriamiento en el piloto (§8). También pide
registrar red y reloj, y detenerse ante un reinicio inesperado, OOM,
corrupción, pérdida persistente de conectividad, alimentación inestable o
temperatura insegura (§§10–11). La línea base de **diez minutos de reposo**
pertenece a Fase 0. El protocolo de benchmark carece de una regla de apagado
por diez segundos. Queda abierta la interpretación de a qué situación se
refería el profesor en clase.
[Playbook, p. 3](../../protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf)

| Acción | Qué cambia | Qué implica para el experimento |
|---|---|---|
| Dejar la Pi encendida y en reposo | Puede bajar la temperatura y se pueden conservar páginas del motor y del sistema de archivos. Linux recupera memoria de caché cuando la necesita. | Permite iniciar cada repetición con el mismo procedimiento de calentamiento y verificar la temperatura inicial. |
| Reiniciar solo el motor | Los búferes internos del proceso se vuelven a inicializar. Linux conserva su caché de archivos y el motor puede volver a cargar páginas durante el arranque. PostgreSQL permite precarga automática si se habilita. | Útil para aplicar configuraciones que requieren reinicio o para estudiar el arranque del motor. Un reinicio del servicio puede seguir leyendo páginas desde RAM. |
| Reiniciar Linux o apagar y volver a encender | Se pierde la caché volátil anterior del motor y de Linux. El arranque y las comprobaciones posteriores vuelven a cargar páginas. | Permite estudiar un arranque reciente con un procedimiento definido. Diez segundos apagada por sí solos no certifican una temperatura comparable ni el estado de la caché de la microSD. En este montaje retirar la alimentación también desconecta el Ethernet USB. |

MongoDB usa la caché interna de WiredTiger y la del sistema de archivos.
PostgreSQL usa `shared_buffers` y la caché del sistema operativo. Al repetir Q1
o Q2 pueden reutilizarse páginas de datos e índices y reducirse las lecturas
de microSD. La memoria usada como caché suele ayudar a la lectura. Para
detectar presión de RAM en la Pi se observarán `MemAvailable`, RSS, actividad
de intercambio si se habilita y el contador OOM. En PostgreSQL una lectura
registrada por el motor puede haber sido atendida por Linux. Para interpretar
la E/S se cotejarán los planes o contadores del motor con los de la microSD.
[WiredTiger 7.0](https://www.mongodb.com/docs/v7.0/core/wiredtiger/) ·
[Búferes de PostgreSQL 17](https://www.postgresql.org/docs/17/runtime-config-resource.html) ·
[Precarga de PostgreSQL](https://www.postgresql.org/docs/17/pgprewarm.html) ·
[Estadísticas de E/S de PostgreSQL](https://www.postgresql.org/docs/17/monitoring-stats.html) ·
[Memoria disponible en Linux](https://docs.kernel.org/filesystems/proc.html)

## Propuesta para A-11

Mantener la Pi encendida entre repeticiones comparables. Aplicar un warm-up
con la consulta y la concurrencia de la celda, separado de la ventana medida.
Entre corridas, dejar el dispositivo en reposo hasta recuperar una banda de
temperatura inicial determinada en el piloto para cada condición térmica.
Si se dispone de temperatura ambiente, registrarla para interpretar las
diferencias entre sesiones. Registrar temperatura del SoC, frecuencia y flags
de limitación antes del warm-up, al iniciar la medición y durante la corrida,
y la duración real del cooldown.
El piloto fijará la duración y el criterio de inicio comunes para las corridas
comparables. [Instrumentos de Raspberry Pi](https://www.raspberrypi.com/documentation/computers/os.html#get-throttled) ·
[Control térmico de Raspberry Pi](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#cooling)

Reservar los reinicios planificados para cambios que los requieran o para
un diagnóstico separado de arranque reciente, si el alumno lo aprueba.
Para ese diagnóstico, preparar el dataset antes de reiniciar, verificar
dispositivo, reloj, motor y condición térmica al volver, y medir la primera
consulta del dataset antes de cualquier precalentamiento o captura de plan
que lo lea. Registrar el identificador del arranque para distinguir un
reinicio planificado previo de uno imprevisto durante una corrida. Guardar
sus resultados aparte de la matriz con warm-up.
Si el cambio requiere desconectar físicamente la Pi, apagar el sistema de
forma ordenada y esperar a que termine. La opción de vaciar la caché de
Linux está pensada para diagnóstico. Cambia solo las cachés limpias del
kernel y puede añadir E/S y CPU al recargarlas. La rutina principal propuesta
evita ese cambio de estado.
[Apagado seguro](https://www.raspberrypi.com/documentation/computers/getting-started.html) ·
[Cachés de Linux](https://docs.kernel.org/admin-guide/sysctl/vm.html#drop-caches)

## Plan por paso

| Paso | Trabajo | Criterio verificable |
|---|---|---|
| 5.1 · Runner mínimo | Ejecutar una consulta con un cliente desde la Mac. Medir latencia de extremo a extremo, P50, P95, P99 y throughput. Cotejar el resultado canónico. | Una corrida con telemetría y una fila de 35 columnas en el orden exacto de §12.2. |
| 5.2 · Concurrencia y recuperación | Añadir clientes 1 → 2 → 5, criterios de parada, checkpoints en la Mac y estados de corrida. Registrar las condiciones iniciales en el CSV o en `meta.json`, según el esquema. | Una interrupción de conexión en una prueba controlada queda registrada, y al reanudar no se duplican filas. |
| 5.3 · Piloto (A-11) | Empezar con un cliente y ampliar solo si hay estabilidad. Hacer tres repeticiones de las celdas del piloto. Seleccionar tamaños, concurrencias, ventanas y umbrales según resultados de recursos y desempeño. | Configuración versionada, evidencia del piloto y ADR de A-11 revisado por el alumno. |

## Criterios de cierre

- Runner ejecutado desde la Mac, salida exacta del CSV y recuperación comprobada.
- Evidencia de tres repeticiones por celda piloto, con fallos registrados y hashes
  de validación de Q1 y Q2.
- A-11 revisada con selección de tamaños, concurrencias, tiempos,
  condiciones de inicio y criterios de parada. Los detalles adicionales
  se conservan en `meta.json`.
- Tras estos tres pasos empieza **6.1 · Matriz final**. El playbook exige al
  menos cinco repeticiones válidas por celda. La disponibilidad de Raspberry B
  y el alcance de la comparación térmica se registrarán con A-12.

## Evidencia de 5.1

La corrida instrumental ejecutó Q1 con 1 000 visitas y un cliente desde la Mac
por USB. El resultado coincidió con el hash de 4.5. La fila conserva las
35 columnas exactas del playbook. Se recalcularon los percentiles y el
throughput con las latencias crudas y el tiempo monotónico. La telemetría
se vinculó con el uptime de la Pi. Los tiempos de esta prueba sirven para
verificar el runner y A-11 queda pendiente del piloto.
[Corrida instrumental](../../results/raw/20261127T173714Z-d9eeaf26/) ·
[Uso del runner](../../runner/README.md)

## Evidencia de 5.2

En Raspberry A se interrumpió el túnel SSH de datos durante la medición de
Q1 con un cliente. La campaña conservó el intento parcial, reanudó esa
repetición con otro identificador y completó las de 2 y 5 clientes. Un
nuevo relanzamiento conservó el mismo CSV y los mismos intentos. Se
cotejaron la cabecera, las latencias y el throughput. Se verificó la
limpieza de la Pi. Queda para A-11 fijar el protocolo con el piloto y
comprobar ambos motores bajo las condiciones seleccionadas.
[Evidencia de recuperación](../../results/raw/recuperacion/edge-a-20261127/)

## Evidencia de 5.3

Se completaron y validaron 48 corridas en Raspberry A por USB,
tres por celda piloto. Se guardaron la temperatura inicial, las ventanas
reales y el costo del muestreador bajo carga. En Q1 de 50 000 visitas
la corrida con menos respuestas completó cinco. A-11 propone ampliar
las ventanas por tamaño y consulta antes de comparar P99.
[Resumen del piloto](../../results/raw/piloto/edge-a-20261127/resumen.json) ·
[ADR-010](../../protocol/decisiones/ADR-010-matriz-del-piloto.md)
