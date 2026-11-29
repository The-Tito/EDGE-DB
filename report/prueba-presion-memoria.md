# Presión de memoria de MongoDB con volumen y concurrencia altos

El [extra de capacidad](anexo-capacidad.md) midió volumen con un cliente y concurrencia con 50 000 visitas. Este ensayo combina ambos factores en la Raspberry A. Usa Q2 sobre el corpus verificado de 400 000 visitas y compara varios niveles de clientes dentro del mismo montaje.

Se conservó MongoDB 7.0.40, la caché de WiredTiger de 0,25 GiB, el uso de archivos temporales permitido por Q2, la conexión USB y el swap desactivado. Cada nivel tiene una repetición. Se modificó el plazo del cliente de 5 a 30 s y la ventana programada de Q2 de 30 a 60 s. El control de un cliente usa esos mismos parámetros. Se conservó el calentamiento de 12 s, el enfriamiento mínimo y los controles térmicos y de telemetría de la matriz. El runner prepara cada cliente antes de medir y deja constancia de la fase que alcanzaron los intentos interrumpidos. [Configuración](../runner/final.yaml) · [Runner del ensayo](../runner/presion_memoria.py)

Se programó una escalada de 1, 2, 4, 8 y 16 clientes, con parada ante el primer intento incompleto o cualquier condición de parada del protocolo. El contador del kernel y sus mensajes permiten comprobar si se mató un proceso por falta de memoria. `MemAvailable` es el margen estimado por Linux, medido desde las muestras del intento. [Evidencia](../results/raw/presion-memoria/edge-a-20261128)

## Resultado

| Clientes | Estado | RAM mínima (MiB) | Consultas/s | P95 (s) | Temperatura máxima (°C) | Contador OOM | Causa de parada |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | completed | 67.32 | 0.31 | 4.18 | 40.78 | 0 | — |
| 2 | completed | 72.03 | 0.67 | 3.21 | 42.93 | 0 | — |
| 4 | completed | 69.61 | 1.70 | 2.83 | 47.77 | 0 | — |
| 8 | completed | 72.96 | 1.34 | 7.39 | 48.31 | 0 | — |
| 16 | completed | 62.71 | 1.64 | 10.78 | 47.77 | 0 | — |

Los cinco escalones completaron la ventana y todos los clientes devolvieron resultados válidos. El kernel mantuvo el contador `oom_kill` en cero y el identificador de arranque se conservó. El mínimo de memoria disponible de este ensayo ocurrió con 16 clientes. Fue de 62,71 MiB, cerca del 14 % de la RAM utilizable de la Pi. Las columnas de memoria y temperatura abarcan todas las muestras de cada intento, incluido el calentamiento. [Registros de la campaña](../results/raw/presion-memoria/edge-a-20261128) · [Estado final del kernel](../results/raw/presion-memoria/edge-a-20261128/kernel-y-estado-final.txt)

El mayor rendimiento observado fue de 1,70 consultas/s con cuatro clientes. Con 16 clientes, el rendimiento fue de 1,64 consultas/s y el P95 subió de 2,83 a 10,78 s. La concurrencia alta aumentó la latencia y mantuvo el rendimiento en un rango parecido. La serie fue exploratoria, con una corrida por nivel, por lo que la variación entre escalones delimita observaciones que requerirían repetición para estimar un umbral estable. El resultado respalda que la Pi completó Q2 con 16 clientes en la ventana ensayada. El ensayo deja abierto el umbral de OOM. [Metadatos y latencias por cliente](../results/raw/presion-memoria/edge-a-20261128)

Al terminar, MongoDB se detuvo correctamente y el montaje se retiró. [Verificación de limpieza](../results/raw/presion-memoria/edge-a-20261128/limpieza.txt)

[Ensayo de OOM global con carga sintética](oom-sintetico.md)
