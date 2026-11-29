# ADR-007 · PostgreSQL de Debian para el piloto en Raspberry A

Aceptado por el alumno el 2026-11-27. D-45 cierra A-08 en el paso 3.6 de T-04.

## Decisión

Usar PostgreSQL 17 de Debian Trixie ARM64 como configuración inicial del piloto.
El artefacto probado fue `17.12-0+deb13u1`. Partir de 64 MiB de búfer compartido,
2 MiB de memoria de trabajo por operación, ocho conexiones configuradas,
consultas sin trabajadores paralelos y JIT desactivado.
[Configuración del ensayo](../../provision/postgres/factibilidad.conf)

## Evidencia y alternativas

El paquete de Debian estaba disponible en los orígenes de la Pi. Tras completar
la instalación, el servidor conservó las seis visitas al reiniciar y Q1 y Q2
reprodujeron las salidas de las sondas de MongoDB. Las ventanas conservaron
memoria disponible y se completaron sin incremento del contador OOM ni flags
térmicos. La rama 18 permite repetir el antecedente y evaluar el efecto de la
E/S asíncrona si las lecturas secuenciales llegan a dominar Q1.
[Factibilidad](../factibilidad.md) · [Comparación de versiones](../postgresql-opciones.md)

## Consecuencias

El piloto definirá la concurrencia y comprobará la memoria y el uso de archivos
temporales con un volumen representativo. Conservar la versión y los ajustes
efectivos de cada ejecución.
