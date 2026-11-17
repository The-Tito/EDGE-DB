---
name: registro-ia
description: Registra el uso de IA en el proyecto (prompts relevantes del usuario, resultado, modelo usado y auditoría del texto generado) en la carpeta ia/. Úsala al cerrar una sesión, al terminar una tarea T-xx o cuando el usuario pida documentar el uso de IA.
---

# Registro del uso de IA

El profesor evalúa que se documenten los modelos de IA usados y que todo texto generado esté auditado.
Este registro es parte de la entrega.

## Qué registrar

1. **`ia/registro-prompts.md`**: una entrada por petición relevante del usuario (las que deciden algo,
   inician una tarea o corrigen el rumbo; no cada mensaje).

   ```
   ## AAAA-MM-DD — <título corto> (T-xx)
   **Modelo:** <nombre y versión>
   **Prompt:** «<texto del usuario, literal o resumido fielmente; marcar si es resumen>»
   **Resultado:** <qué se produjo o decidió, con rutas y commits>
   **Revisión humana:** <qué revisó o cambió el usuario; «pendiente» si aún no>
   ```

2. **`ia/modelos.md`**: si se usó un modelo nuevo o para una tarea nueva, una fila en la tabla
   (modelo, identificador, herramienta, periodo, tareas).

3. **`ia/auditorias/`**: cuando el agente `auditor-reporte` revise una sección, guardar su salida como
   `AAAA-MM-DD-<seccion>.md` junto con lo que se corrigió.

## Reglas

- No inventes prompts: si no está en la conversación, no se registra.
- No registres secretos, contraseñas ni datos personales.
- El texto del reporte asistido por IA debe tener una auditoría antes de la entrega.
