# ADR-005 · DietPi 10.9.3 arm64 para la Raspberry Pi Zero 2 W

Aceptado por el alumno el 2026-11-26. D-40 cierra A-02 en T-13.

## Decisión

Usar DietPi 10.9.3 arm64. El alumno priorizó la memoria disponible para ejecutar cada motor. Las medianas de los tres arranques fueron de 403.7–404.0 MiB con DietPi, 274.0–276.9 MiB con Raspberry Pi OS Lite y 225.1–226.5 MiB con Ubuntu. Ubuntu se midió con los temporizadores de APT pausados (D-39). La evidencia corresponde a reposo en Raspberry A. [Comparación de las nueve corridas](../sistema-operativo.md#7-comparación-de-los-nueve-arranques-14-a-02)

## Consecuencias

La imagen conservada arranca en 10.8.2 y alcanzó 10.9.3 durante la configuración inicial. Verificar la versión al reproducir el entorno. En A-03 se evaluará el intercambio en microSD. En A-04 se probarán SSH y la recuperación de archivos por USB desde la Mac. La latencia de Q1/Q2 y el beneficio de la memoria adicional se comprobarán con carga en el piloto.

Raspberry Pi OS Lite queda como alternativa si el enlace USB en DietPi resulta inestable o la paginación interfiere con las consultas.
