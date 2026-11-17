---
description: Cierra la sesión de EDGE-DB dejando el HANDOFF listo para retomar con /retomar
---

Cierra la sesión de trabajo para que la próxima empiece con `/retomar` sin releer nada.

1. Verifica que no quede trabajo sin commit. Si queda, dilo y pregunta qué hacer; no hagas commit sin
   permiso.
2. Reescribe `protocol/HANDOFF.md` con **solo lo vigente** (no más de ~120 líneas), con estas secciones:
   1. **Estado:** rama actual, PR abiertos, tareas T-xx cerradas y en curso.
   2. **Siguiente tarea:** objetivo e IDs, rama, tabla **«Qué leer»** con comandos `grep` o rangos
      exactos (nunca «leer el archivo X» completo), lo que ya existe, **decisiones pendientes** para el
      usuario y criterios de cierre.
   3. **Después:** las 2 o 3 tareas que siguen.
   4. **Cómo levantar el entorno:** solo si cambió.
   5. **Reglas y trampas vigentes.**
   6. **Deuda abierta.**
3. Mueve a `protocol/HISTORIAL.md`, en una sección con fecha, lo que dejó de ser vigente: resumen de lo
   hecho, trampas resueltas y detalles que solo sirven como referencia.
4. Agrega a `protocol/bitacora.md` las entradas de la sesión que falten.
5. Usa la skill `registro-ia`: prompts relevantes de la sesión en `ia/registro-prompts.md` y el modelo
   usado en `ia/modelos.md`.
6. Detén lo que se levantó (contenedores de la Pi simulada, motores) y resume en 3 a 5 líneas cómo quedó.
