# Etapa 3 · Factibilidad de los motores

> Plan aprobado por el alumno el 2026-11-27 (D-18). Pasos 3.1–3.7 del [plan de implementación](../plan-implementacion.md). Tareas T-04 y T-14.

## Objetivo

Comprobar en Raspberry A si MongoDB y PostgreSQL JSONB pueden ejecutar una prueba de humo
y operar con la memoria disponible. Cada candidato se evalúa por separado. Registrar la
versión, el origen, la configuración, las condiciones de la prueba y el motivo de cada fallo.

## Punto de partida

- La Pi Zero 2 W usa Cortex-A53 y DietPi 10.9.3 arm64 (ADR-005). `arm64` identifica la arquitectura
  del sistema. El paso 3.1 comprobará qué extensiones de CPU y bibliotecas exige cada binario.
- La [Fase 0](../../telemetry/fase0.md) deja una referencia de reposo en Raspberry A con carcasa
  disipadora, Ethernet USB directo, intercambio desactivado y muestreo a 1 Hz (D-41 a D-43).
  A-03, S2 y la validación de RSS y costo del muestreo bajo carga siguen pendientes.
- La prueba de humo usa un conjunto pequeño y desechable para comprobar inserción, consulta
  y persistencia tras reiniciar. La medición con Q1 y Q2 en el tamaño mínimo depende de que
  la etapa 4 defina el dataset y las consultas (A-09, A-10). Si se usan sondas preliminares,
  se documentan sus datos y consultas y se registra como pendiente la medición con el dataset formal.

## Opciones y recomendación

- **A-06 · MongoDB.** Contrastar la línea oficial actual, la rama oficial 4.4.x, compilaciones
  comunitarias y compilación propia. Los paquetes oficiales facilitan rastrear el origen, los
  comunitarios exigen comprobar quién los publicó y una compilación propia exige poder reproducirla.
  Recomiendo verificar primero requisitos del binario, compatibilidad con DietPi y disponibilidad
  de una fuente verificable. Después se puede seleccionar qué candidatos ejecutar en la Pi.
- **A-07 · Alternativa documental.** Recomiendo abrir la evaluación después de A-06 si hay una
  pregunta que justifique la extensión, en especial si MongoDB resulta inviable. Una capa documental
  sobre PostgreSQL añade sobrecosto al mismo motor subyacente. Cualquier alternativa aprobada tendrá
  su propio valor de `engine` y una desviación documentada.
- **A-08 · PostgreSQL.** Comparar el paquete de la distribución con PGDG. El primero reduce las
  dependencias de aprovisionamiento y el segundo amplía las versiones disponibles. Recomiendo
  empezar por la distribución si cubre JSONB y las operaciones de Q1 y Q2, y elegir los ajustes
  de memoria con la evidencia de la Pi. Comparar `shared_buffers`, `work_mem`, conexiones,
  paralelismo y JIT como parte del paso 3.5.

## Plan por paso

| Paso | Qué se hará | Evidencia o verificación |
|---|---|---|
| 3.1 · Investigar MongoDB | Contrastar ARMv8.0 y los requisitos de las versiones oficiales. Revisar procedencia, soporte, dependencias y operaciones de Q1/Q2 en las opciones candidatas. | [Opciones de MongoDB](../../protocol/mongodb-opciones.md) con fuentes y recomendación de candidatos. |
| 3.2 · Probar candidatos en A | Verificar el aprovisionamiento inicial por SSH, incluido el montaje, el reloj y la ausencia de otro motor. Probar la versión oficial actual y luego las opciones autorizadas, una por vez. | [Registro del ensayo](../../protocol/factibilidad.md) con versión, código de salida y error observado. Distinguir fallos de instalación, arranque, memoria y consulta. Verificar limpieza entre candidatos. |
| 3.3 · Resolver A-06 | Comparar arranque, soporte, procedencia, memoria basal y compatibilidad con las consultas. Presentar al alumno la versión recomendada o la conclusión de inviabilidad en el montaje evaluado. | ADR con la decisión del alumno y fila en `protocol/factibilidad.md`. |
| 3.4 · Resolver A-07 si procede | Evaluar la utilidad de una extensión y, si el alumno la aprueba, su compatibilidad con ARMv8.0, memoria y Q1/Q2. Identificar el motor subyacente y el costo adicional. | Tabla y ADR. Registrar desviación e identificador de motor si se incorpora. |
| 3.5 · Preparar PostgreSQL | Comparar distribución y PGDG. Proponer versión y ajustes iniciales con presupuesto de memoria para el sistema y los clientes. | [Opciones de PostgreSQL](../../protocol/postgresql-opciones.md) con justificación y riesgos. |
| 3.6 · Verificar PostgreSQL | Instalar, configurar, iniciar, insertar, consultar, reiniciar, comprobar persistencia, apagar y desinstalar. Medir memoria en reposo y durante la consulta. | Scripts de T-04, logs exportados a la Mac, verificación de limpieza, ADR de A-08 y fila de factibilidad. |
| 3.7 · Verificar MongoDB si es viable | Ejecutar el mismo ciclo con el candidato aprobado, con caché de WiredTiger explícita. Si A-06 concluyó inviabilidad, vincular los fallos observados al alcance de T-04. | Logs y configuración de T-04, fila en `protocol/factibilidad.md` y verificación de limpieza. |

## Criterios de cierre

- Opciones y decisiones A-06 a A-08 trazables a las fuentes, los ensayos y la aprobación del alumno.
  Registrar si A-07 se evaluó o quedó fuera del alcance y por qué.
- Para cada motor viable, ciclo completo de T-04 en Raspberry A, con prueba de persistencia,
  memoria basal y bajo consulta, y revisión de procesos, servicios, puertos y paquetes tras
  desinstalar. La Mac conserva versiones, configuraciones y logs de los ensayos exitosos,
  fallidos o interrumpidos en `results/raw/factibilidad/<motor>/<fecha>/`.
- Si MongoDB resulta inviable, registrar qué parte del ciclo de T-04 quedó sin verificar y llevar
  ese alcance a la auditoría del alumno. Los parámetros definitivos de intercambio, el costo de
  la telemetría bajo carga y los límites de la matriz se decidirán con evidencia del piloto.
- El alumno revisa cada paso antes de avanzar y confirma los criterios de cierre en la bitácora.

## Evidencia para la revisión de cierre

- **A-06 y A-08.** Se confirmaron MongoDB 7.0.40 comunitario (D-44) y PostgreSQL
  17.12 de Debian (D-45) con configuraciones iniciales para el piloto.
  [ADR-006](../../protocol/decisiones/ADR-006-mongodb.md) · [ADR-007](../../protocol/decisiones/ADR-007-postgresql.md)
- **A-07.** El paso 3.4 queda fuera del alcance de esta etapa. MongoDB completó
  el ciclo en Raspberry A y el experimento mantiene el alcance de dos motores.
  Se puede reconsiderar una extensión si aparece una pregunta experimental que
  la justifique.
- **Ciclos en Raspberry A.** Ambos motores completaron la prueba de persistencia,
  Q1 y Q2 y la limpieza. Se conservaron capturas en reposo y bajo consulta y
  se cotejaron los manifiestos SHA-256 de las corridas de factibilidad. El alumno
  confirmó la revisión de 3.7 y GitHub muestra integrado el PR #26.
  [Factibilidad](../../protocol/factibilidad.md)
- **Alcance de las mediciones.** Las consultas de factibilidad usan seis visitas
  sintéticas. La equivalencia con el dataset formal se comprobará en la etapa 4
  y el comportamiento bajo carga en el piloto. T-04 sigue abierta para sus
  entregables generales de aprovisionamiento.
