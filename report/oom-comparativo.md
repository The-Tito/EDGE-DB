# Presión de memoria con agregaciones en Raspberry A

Este ensayo repite la agregación de MongoDB y evalúa una consulta equivalente en PostgreSQL. Los dos motores se montan por separado en la Raspberry A, sin swap y con clientes en la Mac por Ethernet USB. Ambas consultas toman el mismo prefijo del corpus verificado, agrupan por paciente y día UTC, conservan un documento representativo por grupo y devuelven un resumen. Se validan los conteos de visitas y grupos contra los datos fuente. La representación interna y el tamaño en bytes del documento dependen del motor. [Consulta de MongoDB](../runner/oom_mongodb.py) · [Consulta de PostgreSQL](../workloads/postgres/oom_grupos.sql) · [Ensayo anterior](oom-mongodb.md)

MongoDB se ejecuta con el perfil previo y `allowDiskUse: false` para esta consulta. PostgreSQL comienza con `work_mem = 2 MB`, el perfil original. Si completa los cinco escalones, se prueba una configuración de presión mediante cambios de `work_mem` limitados a las sesiones de carga. Para calibrarla se usa una consulta válida y el plan de ejecución con contadores de bloques temporales. Cada nivel ofrece una ventana de 60 segundos para emitir nuevas solicitudes y deja terminar la última solicitud de cada cliente dentro de su plazo. [Configuración de PostgreSQL](../provision/postgres/factibilidad.conf) · [Runner de PostgreSQL](../runner/oom_postgres.py)

Los máximos de operaciones activas corresponden a muestras recibidas del motor. La RAM mínima se estima a partir de `MemAvailable` en las muestras de cada escalón, ajustadas con el desfase entre la Pi y la Mac. Las capturas del kernel se escribieron en la microSD y se retransmitieron a la Mac. El límite de servicio y cualquier OOM confirmado se atribuyen a la consulta, la configuración y la ventana ensayadas. [Crudos y calibración de reloj](../results/raw/oom-comparativo/edge-a-20261128)

## Repetición de MongoDB

La consulta aislada validó los conteos de 100 000 visitas y grupos. En la ventana con un cliente se validaron ocho respuestas y el mínimo de memoria disponible fue de 25,02 MiB. Con dos clientes se perdieron las muestras y ambos clientes cancelaron sin respuestas válidas. El contador OOM se mantuvo en cero hasta la última muestra recibida. Tras el fallo, la Pi conservó respuesta ICMPv6 y conexión TCP al puerto de SSH. El saludo de SSH quedó incompleto y el túnel de MongoDB dejó de responder. [Tabla de escalones](tablas/oom-comparativo.md) · [Intentos y telemetría](../results/raw/oom-comparativo/edge-a-20261128/mongo-100k) · [Pruebas de recuperación](../results/raw/oom-comparativo/edge-a-20261128/recuperacion-red.txt)

## Diagnóstico posterior y PostgreSQL

El arranque cambió durante MongoDB. Los contadores corresponden a arranques distintos.

[Tabla de escalones](tablas/oom-comparativo.md) · [Registro físico](../results/raw/oom-comparativo/edge-a-20261128)

## Diagnóstico posterior y PostgreSQL

Se observó un nuevo arranque al recuperar el acceso tras el ensayo de MongoDB. Los contadores corresponden a arranques distintos.

PostgreSQL conservó el identificador de arranque. El contador OOM pasó de 0 a 0.

Con 100000 visitas y `work_mem=2 MB`, PostgreSQL completó 2 ventanas. El mayor escalón completo fue de 2 clientes. El primer escalón interrumpido fue de 3 clientes.

[Tabla de escalones](tablas/oom-comparativo.md) · [Registro físico](../results/raw/oom-comparativo/edge-a-20261128)
