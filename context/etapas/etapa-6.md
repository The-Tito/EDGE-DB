# Etapa 6 · Matriz, análisis y reporte

Plan revisado por el alumno e integrado en `develop` con el PR #37.
D-48 fija los parámetros de Raspberry A
a partir del piloto de la etapa 5. El paso 6.1 comprende la preparación
del runner y la ejecución de la matriz.
[Plan general](../plan-implementacion.md#etapa-6--matriz-análisis-y-reporte) ·
[ADR-010](../../protocol/decisiones/ADR-010-matriz-del-piloto.md)

## Objetivo y alcance

Caracterizar el rendimiento, los recursos y la estabilidad de MongoDB 7.0.40
y PostgreSQL 17.12 JSONB en Raspberry A con disipador. Comparar el efecto
del volumen con un cliente y el de la concurrencia con 50 000 visitas.
Usar Q1 y Q2 con los datasets y las huellas de la etapa 4. Los tamaños de
5 000, 10 000 y 25 000 visitas quedan como candidatos para una ampliación
con calibración previa.
[Configuraciones de motores](../../protocol/factibilidad.md) ·
[Referencias de Q1 y Q2](../../results/raw/validacion/dataset-edge-a-20261127/)

## 6.1 · Configuración y ejecución en Raspberry A

| Visitas | Consulta | Clientes | Medición | Válidas por motor |
|---:|---|---|---:|---:|
| 1 000 | Q1 y Q2 | 1 | 20 s | 10 |
| 50 000 | Q1 | 1, 2 y 5 | 300 s | 15 |
| 50 000 | Q2 | 1, 2 y 5 | 30 s | 15 |

Son 16 celdas entre los dos motores, con cinco repeticiones válidas por celda.
Los 80 intentos válidos previstos suman 2 h 51 min 40 s de medición. El
calentamiento y el enfriamiento nominales elevan el subtotal a 3 h 14 min 20 s.
La estimación de 3,5 a 4 h añade preparación. La espera térmica, los cambios
de motor y los reintentos pueden alargar la campaña.
[Cálculo y evidencia del piloto](../../protocol/decisiones/ADR-010-matriz-del-piloto.md)

1. Versionar los parámetros finales del runner con sus 16 celdas y una salida
   propia de 6.1. Incorporar una pausa después de la primera válida de cada
   celda para revisar las trazas. Verificar desde la Mac que la reanudación
   conserva la configuración, los identificadores y los datos ya guardados.
2. Comprobar Raspberry A y el montaje por Ethernet USB. Registrar inventario,
   arranque, espacio disponible, memoria, condición térmica, firmware, RTT y
   desfase de relojes. Mantener la Pi encendida y el intercambio desactivado
   como en el piloto. Instalar un motor por vez y verificar versión,
   configuración, carga y SHA-256 de cada dataset contra las referencias.
   Conservar sus recibos en la Mac y comprobar la retirada de un motor antes
   de montar el siguiente. [Montaje USB](../../telemetry/conexion.md) ·
   [Procedimiento de carga](../../workloads/README.md)
3. Para cada repetición, exigir tres lecturas consecutivas del SoC a 46 °C
   o menos antes de empezar, con un plazo de espera de 90 s. Ejecutar 12 s
   nominales de calentamiento y un enfriamiento mínimo de 5 s. Registrar
   duraciones efectivas. Interrumpir al llegar a 70 °C o ante avisos de
   voltaje o limitación, reinicio, OOM o pérdida de conexión. Una respuesta
   que difiere de la referencia invalida el intento. Conservar el estado,
   la causa y los datos disponibles para reanudar.
4. Empezar con un cliente. Revisar la primera repetición de **cada celda**
   antes de seguir con las otras cuatro. Confirmar ventana completa,
   telemetría usable, validación canónica y cumplimiento de los criterios
   de parada. Si se cumplen, contar esa corrida como la primera de las cinco.
   Si hay un fallo, diagnosticarlo antes de reintentar o de aumentar la
   concurrencia. Las ventanas, en especial los 300 s de Q1, requieren esta
   comprobación porque proceden de ensayos de 12 s.
5. Registrar cuántas respuestas sustentan P99 por repetición. Si hay menos de
   100 y el intento cumple el protocolo, conservarlo y señalar el soporte
   limitado de P99. Si hay evidencia para modificar una ventana, revisar
   D-48 y documentar la nueva duración común para ambos motores y todas las
   concurrencias del mismo tamaño y consulta antes de volver a medir.

El paso se verifica con el CSV de 35 columnas del playbook §12.2, trazas
crudas y cinco repeticiones válidas por celda. Si alguna celda alcanza un
límite operativo, la evidencia y los intentos quedan disponibles para
registrar el alcance logrado y el motivo del límite.

## 6.2–6.4 · Análisis, reporte y alcance térmico

| Paso | Trabajo | Criterio verificable |
|---|---|---|
| 6.2 · Consolidación (T-10) | Calcular mediana, IQR y conteos de repeticiones válidas, fallidas e interrumpidas por celda. Generar figuras de latencia, throughput, memoria, CPU, I/O, temperatura y frecuencia. Preservar los extremos y documentar cualquier exclusión. | Regenerar tablas y figuras desde los crudos. Las columnas de energía quedan vacías según DV-02. |
| 6.3 · Reporte (T-11) | Describir métodos y factibilidad, explorar fallos y distribuciones, presentar resultados por celda y vincular el diagnóstico con telemetría o planes de ejecución. | PDF LaTeX con cifras generadas desde `results/` y auditoría del texto contra la evidencia. |
| 6.4 · A-12 | Confirmar disponibilidad e inventario de Raspberry B y si el disipador se puede intercambiar. Si se incorpora B, caracterizarla y pilotearla antes de ampliar la matriz. | ADR y sección del reporte que reflejen las condiciones realmente medidas y los límites de la comparación. |

La matriz de A caracteriza la temperatura, la frecuencia y la estabilidad
con su disipador. Para atribuir diferencias al disipador, el playbook §11
recomienda medir ambas tarjetas con y sin él y controlar el montaje y el
ambiente. Si cada tarjeta se mide solamente en su condición original,
el contraste es descriptivo porque también cambia la unidad física.
Si solo se dispone de A, el alcance de M4 queda en la caracterización de
ese montaje. La temperatura ambiente sigue pendiente de medición.
[Playbook §§8, 10–12](../../protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf) ·
[A-12](../decisiones.md) · [DV-02](../../protocol/desviaciones.md)

## Ampliación propuesta

[Plan del extra de capacidad](extra-capacidad.md) para explorar los límites
por volumen y concurrencia después del cierre de la matriz de Raspberry A.

## 6.5 · Runbook sin acceso a la Pi (T-12, D-57)

**Objetivo.** Reunir en `protocol/runbook-dia-pi.md` los pasos para repetir el experimento, desde grabar
la microSD hasta regenerar el reporte. Hoy esos pasos están repartidos en siete README y unos 20
scripts, y la red cambió a mitad del experimento: primero el hotspot Wi-Fi y después Ethernet por USB.

**Restricción.** Desde el 2026-11-28 no hay acceso a la placa, así que el ensayo de punta a punta que
pedía el plan ya no es posible.

| Opción | A favor | En contra |
|---|---|---|
| **A. Runbook con lo ejecutado y verificación sin la Pi** | Cada paso remite a un script y a la evidencia de una ejecución real; los comandos se comprueban en la Mac; un lector en frío prueba si se entiende | No se vuelve a ensayar en la placa y hay que declararlo |
| B. Runbook sin verificación | Más rápido | No demuestra el criterio de cierre |
| C. Dejar T-12 abierta | Honesto | La etapa 6 queda incompleta |

**Decisión (D-57): opción A.** La eligió el alumno el 2026-11-28.

**Pasos.**
1. Registrar la decisión y este análisis.
2. Escribir el borrador en ocho fases: Mac, microSD y DietPi, acceso y preflight, instalación del motor,
   carga, matriz, retiro y respaldo. Cada paso lleva comando, resultado esperado, tiempo estimado, qué
   hacer si falla y la evidencia de su ejecución.
3. Verificar en la Mac cada comando, opción, ruta y enlace contra los scripts.
4. Pedir a un agente sin contexto que siga el runbook y anote sus dudas, y corregirlas.
5. Cerrar T-12 con sus preguntas «Para defender».

**Criterio de cierre (reemplaza el del plan).**
1. Cada paso cita su script y la evidencia de una ejecución real en la Raspberry A.
2. Los tiempos estimados salen de los registros de las corridas.
3. Los comandos y sus opciones se verificaron en la Mac.
4. La lectura en frío no deja preguntas abiertas.
5. Se declara que el runbook no se volvió a ensayar en la placa.
