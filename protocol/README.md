# Protocolo

Especificación, decisiones (ADR) y registro del experimento, según el playbook §13. El plan, el análisis
inicial y la memoria de trabajo (grafo de conocimiento, análisis por etapa) están en `../context/`.

| Archivo | Contenido |
|---|---|
| `EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf` | Playbook del profesor (especificación) |
| `decisiones/` | Decisiones de diseño (ADR) |
| `evidencia/` | Capturas y documentos que respaldan decisiones externas (profesor, compras) |
| `bitacora.md` | Registro cronológico: paso · resultado · decisión · evidencia |
| `supuestos.md` | Supuestos S1–S10 del playbook con estado, forma de verificarse, etapa y evidencia |
| `desviaciones.md` | Diferencias con el playbook (DV-xx): motivo, impacto y ADR |
| `sistema-operativo.md` | Selección del SO (T-13): criterios, descartes, candidatos, protocolo y comparación |
| `runbook-dia-pi.md` | Pasos para repetir la matriz formal en la placa, desde la microSD hasta consolidar (T-12, D-57) |

[Equivalencias de Q1 y Q2](equivalencias-orders.md) · [Factibilidad](factibilidad.md)

## Fuentes

### Instrucciones del profesor (recibidas el 2026-11-15, transcripción literal)

> Tal como se mencionó en clase, con las dos tarjetas se hará el experimento con ligeras modificaciones.
> El documento adjunto plantea supuestos que deben revisarse, confirmarse y documentarse antes de empezar
> la prueba.
>
> Se va a revisar lo siguiente:
> 1. Repositorio con todo el proceso, incluyen agentes, rules, skills, tools, prompts y csv.
> 2. Coincidencias conceptuales entre repositorios, de encontrar código clonado, resultados falsos, o
>    copias de archivos entre entregas, todas serán invalidadas.
> 3. Reporte de análisis de resultado en 3 niveles: Exploratorio, Descriptivo y Diagnóstico (ojo con las
>    conclusiones genéricas). Reporte en latex y pdf, en su carpeta reporte dentro del repositorio.
> 4. Se documentará modelos de IA utilizados para el desarrollo del experimento.
>
> El uso de IA generativa sin auditar o texto genérico sin significado en el reporte invalida la entrega.
>
> Las primeras 4 entregas que cumplan con lo requerido estarán excentos de la evaluación de contenidos de
> la tercera unidad.

### Pregunta sobre el dataset (2026-11-16)

**Pregunta del alumno:** si se usa el dataset del experimento anterior o el adjunto en el playbook, dado
que el playbook pide «usar el esquema lógico del experimento antecedente».

**Respuesta del profesor** (captura en `evidencia/2026-11-16-respuesta-profesor-dataset.png`):
«Lógico. Digamos así. Tenemos unos [datos] los metemos en la bd luego consultamos».

**Interpretación adoptada:** se conserva el **esquema lógico** (estructura del documento y patrón de las
consultas) del antecedente propio (`visitas`, proyecto Bariatría) y los datos se generan de nuevo. La
respuesta no excluye explícitamente `orders`; la elección y su justificación quedan en el ADR del dataset.
