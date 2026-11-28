# Agotamiento de RAM con una carga sintética en Raspberry A

El ensayo mide cuándo el kernel de Raspberry A en reposo, sin swap ni motores de base de datos activos, se queda sin memoria mientras un solo proceso reserva RAM anónima. El proceso lee de `/dev/zero` en bloques de cuatro MiB que conserva en memoria. Por cada bloque registra el total solicitado y confirma el paso solo tras completar la lectura. El proceso se configura como víctima preferente con `oom_score_adj=1000`. El controlador de memoria de cgroups estaba desactivado en el arranque. [Diseño D-49](../context/decisiones.md) · [Carga sintética](../runner/oom_sintetico.pl) · [Estado inicial](../results/raw/oom-sintetico/edge-a-20261128/estado-inicial.txt)

## Punto de quiebre observado

El último total completo y el total solicitado al ocurrir el OOM delimitan un intervalo de un escalón. El RSS anónimo informado por el kernel abarca la memoria residente del proceso, incluso la que usa el intérprete. `MemAvailable` se tomó antes y después de los escalones como estimación del margen disponible para nuevas asignaciones. [Tabla generada](tablas/oom-sintetico.md) · [Registro de escalones](../results/raw/oom-sintetico/edge-a-20261128/escalones.log)

El registro del kernel marca `global_oom` y confirma la muerte del mismo PID que estaba solicitando memoria. El contador se incrementó una vez. La Pi conservó el identificador de arranque y respondió por USB tras liberar la memoria. La preparación inicial detectó que faltaba el módulo de temporización de Perl y se sustituyó por una operación del intérprete base. Ese intento previo terminó al compilar el script, antes de reservar memoria. [Registro del kernel](../results/raw/oom-sintetico/edge-a-20261128/kernel.log) · [Estado final](../results/raw/oom-sintetico/edge-a-20261128/estado-final.txt) · [Verificación del intérprete](../results/raw/oom-sintetico/edge-a-20261128/verificacion-interprete)

El intervalo corresponde a la RAM solicitada por esta carga sintética, en una sola ejecución y con el sistema en reposo. La campaña de consultas midió latencia y rendimiento bajo carga de base de datos, con el contador OOM en cero en los niveles ensayados. [Ensayo con MongoDB](prueba-presion-memoria.md)

Para regenerar la tabla desde la raíz, ejecutar `python3 -m runner.resumir_oom_sintetico`. El validador coteja el PID, el contador, la señal de terminación, el identificador de arranque y los dos escalones.
