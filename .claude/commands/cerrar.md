---
description: Cierra la sesión de EDGE-DB reescribiendo HANDOFF.md y pasando lo resuelto a HISTORIAL.md
---

Cierra la sesión de trabajo para que la próxima empiece con `/retomar` sin releer nada.

1. Revisa que no quede trabajo sin commit (`git status --short`). Si queda, dilo y pregunta qué hacer;
   **no hagas commit sin permiso**.
2. Reescribe `HANDOFF.md` (raíz del repo, local) con **solo lo vigente**, sin pasar de ~120 líneas. Conserva
   el encabezado (actualiza la fecha y el tema del cierre) y estas seis secciones:
   1. **Estado:** rama actual, commits y PR abiertos con su **orden de fusión y dependencias**, tareas
      T-xx cerradas y en curso, etapa y paso del plan (§3), hardware disponible.
   2. **Siguiente tarea:** objetivo con IDs (T-xx, A-xx, S-xx, ADR-xxx), rama, tabla **«Qué leer»** con
      comandos `grep -n` o `sed -n X,Yp` exactos (nunca «leer el archivo X» completo), lo que ya existe en
      el repo, **decisiones pendientes** para el usuario (cada una con tu recomendación), puntos de diseño
      y criterios de cierre.
   3. **Después:** las 2 o 3 tareas que siguen, en orden.
   4. **Cómo levantar el entorno:** comandos exactos; se actualiza solo si cambió.
   5. **Reglas y trampas vigentes:** lo que hay que recordar para no repetir errores.
   6. **Deuda abierta.**
3. Mueve a `HISTORIAL.md` lo que dejó de ser vigente, en una sección nueva al final con el formato
   `## Sesión AAAA-MM-DD: tema`: resumen de lo hecho, trampas ya resueltas y detalles que solo sirven
   como referencia.
4. Verifica que `context/decisiones.md` y `context/kg.json` tengan las decisiones de la sesión y el
   estado actual de etapas, tareas y supuestos (`jq empty context/kg.json` para validar el JSON). Si falta
   algo, agrégalo y pide permiso para el commit.
5. Agrega a `protocol/bitacora.md` las entradas de la sesión que falten (este archivo sí se versiona).
6. Usa la skill `registro-ia`: prompts relevantes de la sesión en `ia/registro-prompts.md` y el modelo
   usado en `ia/modelos.md`.
7. Detén los servicios que se levantaron en la sesión (contenedores, motores, procesos en la Pi) y resume
   en 3 a 5 líneas cómo quedó todo.
