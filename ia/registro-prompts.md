# Registro de prompts

Peticiones relevantes del alumno al asistente y su resultado. Formato y reglas: skill `registro-ia`.

## 2026-11-15 — Análisis del experimento
**Modelo:** Claude Opus 5.5
**Prompt (resumen fiel):** se comparten las instrucciones del profesor y el playbook; se pide guardar el
playbook, analizar qué se va a realizar, qué implica y qué problemas pueden ocurrir, y revisar el
experimento anterior (Docker) como antecedente.
**Resultado:** `context/analisis-inicial.md` (objetivo, entregables, cambios respecto al antecedente,
supuestos S1–S10, riesgos, decisiones abiertas).
**Revisión humana:** el alumno pidió aclarar la parte del dataset y qué es un dataset.

## 2026-11-16 — Dataset: ¿playbook, antecedente u otro caso?
**Modelo:** Claude Opus 5.5
**Prompt:** «la parte del dataset no comprendo, se solicita usar el mismo del anterior, se puede buscar
otro caso, se usa el que viene en el playbook, seria mejor preguntar?, explicame»
**Resultado:** explicación de la ambigüedad de «antecedente», tres opciones con pros y contras, y un
mensaje sugerido para el profesor.
**Revisión humana:** el alumno envió la pregunta al profesor con sus propias palabras.

## 2026-11-16 — Interpretación de la respuesta del profesor
**Modelo:** Claude Opus 5.5
**Prompt (resumen fiel):** se comparte la captura de la respuesta del profesor.
**Resultado:** interpretación («se conserva el esquema lógico, los datos se generan de nuevo») registrada
en `protocol/README.md`.
**Revisión humana:** el alumno decidió usar el esquema de `visitas` (Bariatría).

## 2026-11-16 — Dataset pensando en una publicación
**Modelo:** Claude Opus 5.5
**Prompt:** «si tengo en mente como practica o solo como para probar crear un paper o publicacion o algo
para dar a conocer el resultado de este experimento cual de las dos opciones es mejor, usar la del
playbook o el de bariatria»
**Resultado:** comparación por motivación, novedad, validez externa y reproducibilidad; recomendación de
Bariatría presentada como patrón de carga genérico con tabla de equivalencias.
**Revisión humana:** aceptada.

## 2026-11-16 — Avanzar sin la Raspberry
**Modelo:** Claude Opus 5.5
**Prompt (resumen fiel):** el alumno no tiene aún la Raspberry (será la A, con disipador), muestra la
microSD comprada y propone avanzar con Docker todo lo posible para que, al tener la tarjeta, solo haya
que probar, ajustar y finalizar.
**Resultado:** separación entre lo que se puede preparar (Pi simulada, runner, telemetría, generador,
consultas, reporte) y lo que solo se obtiene en hardware; regla de no reportar cifras de Docker.
**Revisión humana:** aceptada.

## 2026-11-16 — Plan para implementar con Fable 5.2 y metodología propia
**Modelo:** Claude Opus 5.5
**Prompt:** «sí, escribe el plan y luego cambiamos a Fable aquí, de este proyecto de hidama extrae las
reglas o lo que pueda ser util para que Fable trabaje segun mi metodologia, indicame que vez y que
recomiendas incluir y te confirmo»
**Resultado:** `context/plan-implementacion.md` (T-01 a T-12) y propuesta de qué adoptar de la
metodología del alumno (sesiones con HANDOFF, git flow, commits sin coautoría de IA, ADR) y qué agregar
(reglas del experimento, agente auditor, skills).
**Revisión humana:** aprobada al indicar el repositorio y pedir empezar.

## 2026-11-16 — Repositorio y estructura
**Modelo:** Claude Opus 5.5
**Prompt:** «aqui el repositorio: git@github.com:The-Tito/EDGE-DB.git — puedes empezar a trabajar
subiendo lo que creemos, proponme 3 estructuras de carpetas (arquitectura) quiero un trabajo ordenado»
**Resultado:** tres estructuras propuestas (playbook §13, fases numeradas, paquete de Python); el alumno
eligió la del playbook §13 y confirmó trabajo individual. Estructura, `CLAUDE.md`, `.claude/`, `ia/` y
`protocol/` creados y subidos.
**Revisión humana:** elección de estructura y modalidad por el alumno.

## 2026-11-16 — Avanzar paso a paso en lugar de delegar a Fable
**Modelo:** Claude Opus 5.5
**Prompt:** «cambio de planes, por temas de aprendizajes quiero ir realizando poco a poco el experimento,
paso a paso e ir auditoriando el avance, entonces quita de los planes realizarlo con Fable»
**Resultado:** se quitó Fable 5.2 del plan, de `ia/modelos.md` y del HANDOFF; se agregó a `CLAUDE.md` la
forma de trabajo paso a paso (explicar, mostrar, esperar auditoría, preguntas para defender).
**Revisión humana:** pendiente.
**Cierre (2026-11-28):** el alumno confirmó esta forma de trabajo como D-11 y la aplicó en todo el
experimento.

## 2026-11-19 — Plan de acción con la Raspberry en mano
**Modelo:** Claude Opus 5.5
**Prompt:** «fusionado, hagamos un plan de accion que debemos hacer, paso a paso, ya tengo en mis manos
la rasp»
**Resultado:** plan en etapas con qué se aprende y cómo se verifica cada paso; propuesta de retirar la
Pi simulada y QEMU.
**Revisión humana:** el alumno pidió agregar la selección del sistema operativo (siguiente entrada).

## 2026-11-19 — Selección del sistema operativo como fase propia
**Modelo:** Claude Opus 5.5
**Prompt:** «una cosa, debemos instalarle el sistema a la rasp, hay que evaluar distintas opciones,
sabemos que esta limitado, graficos, sin graficos, solo terminal o hasta modificar una version existente
buscando un mejor performance. Agregalo en alguna fase o una propia que debemos hacer esa busqueda y
analisis»
**Resultado:** tarea T-13 y etapa 1 «Sistema operativo» en el plan: criterios de descarte, candidatos,
medición en reposo, elección por ADR y ajustes medidos antes y después.
**Revisión humana:** pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-13 en
la bitácora.

## 2026-11-19 — Planeación completa paso a paso
**Modelo:** Claude Opus 5.5 (modo de planeación)
**Prompt:** «realiza la planeacion completa, del paso a paso, recuerda que haremos analisis tanto del
sistema como del mongo o alternativas, aun no cerramos nada en ese momento haremos el analisis de cada
cosa»
**Resultado:** plan por etapas 0–6 con decisiones abiertas A-01 a A-12 y T-14, guardado en
`context/plan-implementacion.md` §3. Antes de escribirlo se preguntó al alumno el alcance de las
alternativas a MongoDB y si medir un SO con escritorio.
**Revisión humana:** el alumno eligió analizar otros motores documentales, descartó medir el SO gráfico y
aprobó el plan.

## 2026-11-21 — Metodología de sesiones con /retomar y /cerrar (T-01)
**Modelo:** Claude Opus 5.5
**Prompt (resumen fiel):** configurar las sesiones con dos comandos, `/retomar` y `/cerrar`: un
`HANDOFF.md` de no más de ~120 líneas que sea lo único que se lee al retomar, un `HISTORIAL.md` que nunca
se lee al retomar, ambos fuera del repositorio vía `.git/info/exclude`; revisar el proyecto con comandos
baratos y presentar un plan antes de escribir; sin commit.
**Resultado:** se encontró que la metodología ya existía, con los archivos versionados en `protocol/`; se
propuso moverlos a la raíz y excluirlos. Se actualizaron los comandos, `CLAUDE.md` §Sesiones, los README
e `ia/modelos.md`, en la rama `feature/T-01-sesiones`.
**Revisión humana:** el alumno eligió mover y excluir los archivos y crear rama nueva, revisó los archivos
y pidió agregar la bitácora, hacer el commit y abrir el PR.

## 2026-11-21 — Análisis por etapa, commits y carpeta context/ con grafo de conocimiento (T-01)
**Modelo:** Claude Opus 5.5
**Prompt:** «antes, en cada paso realizaras un analisis y breve planeacion, no tiene que ser en cada 0.1,
0,2, etc pero si por lo menos en cada 1, 2, en el cual se requiera realizar un analisis, deja esto
registrado, tambien utilizaremos una correcta metodologia de commits, usando gitflow, y commits por
implementacion, y consideras buena estrategia crear un KN (grafo de conocimiento) en .json para optimizar
consultas de informacion e ir registrando todo ahi, de igual manera no quiero perder decisciones,
manejaremos una carpeta /context la cual guardara todos los registros, en el caso de hacer el KG aqui
estara, planes, etc etc»
**Resultado:** análisis con recomendación (grafo como índice ligero para evitar dos fuentes de verdad;
`context/` sin romper la estructura del playbook §13). Se crearon `context/` (plan y análisis movidos,
`decisiones.md`, `kg.json`, `README.md`) y las reglas en `CLAUDE.md`, `/retomar` y `/cerrar`, en cuatro
commits en `feature/T-01-context`.
**Revisión humana:** el alumno eligió las tres opciones recomendadas (alcance de `context/`, grafo ligero,
HANDOFF local); revisión del PR pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-01 en
la bitácora.

## 2026-11-21 — Análisis de la etapa 0 (T-01, T-02)
**Modelo:** Claude Opus 5.5
**Prompt:** «ya fusioné el PR, empieza con el análisis de la etapa 0»
**Resultado:** `context/etapas/etapa-0.md`: análisis de pre-commit (tres opciones), agrupación de ADR,
análisis previo de A-01, supuestos y desviaciones (DV-01), riesgos, plan por ramas y criterios de cierre.
**Revisión humana:** el alumno aprobó el análisis y eligió las cuatro opciones recomendadas (D-21 a D-24).

## 2026-11-21 — Paso 0.1: pre-commit (T-01)
**Modelo:** Claude Opus 5.5
**Prompt:** «ya fusioné el PR, empieza con el paso 0.1» y, tras la explicación de cada hook y sus
versiones, «sí, empieza con la instalación».
**Resultado:** versiones verificadas en GitHub con fecha; `.pre-commit-config.yaml`, validador del grafo
(`context/validar_kg.py`) y pruebas de bloqueo (llave falsa, token falso, arista rota), todas rechazadas.
**Revisión humana:** el alumno aprobó la explicación y la instalación; revisión del PR y confirmación del
cierre de T-01 pendientes.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-01 en
la bitácora.

## 2026-11-21 — Paso 0.2: ADR esenciales (T-02)
**Modelo:** Claude Opus 5.5
**Prompt:** «sí, cierra T-01, ya fusioné el PR, sigue con el paso 0.2»; durante la revisión: «que es lo
que debo aprobar? y explicame mejor la parte de la tabla de equivalencia», «no es necesario o afecta no
tener la parte de geolocalizacion?», «sí, ajústalo así y apruébalo».
**Resultado:** ADR-001 de ejemplo escrito desde el playbook §5 y §6, la respuesta del profesor y el
antecedente (`docs/decisiones.md` §1, §4, §8, leídos por rango); reorganizado por consulta tras la revisión.
ADR-002 a ADR-004 con el mismo formato; retiro de `simulator/`.
**Revisión humana:** el alumno cuestionó la tabla de equivalencia y la falta de geolocalización antes de
aprobar ADR-001; aprobó ADR-002 y ADR-003 (incluido el rechazo de corridas por `hostname`) y eligió
retirar el simulador (A-01).

## 2026-11-21 — Paso 0.3: supuestos y desviaciones (T-02)
**Modelo:** Claude Opus 5.5
**Prompt:** «ya fusioné el PR, sigue con el paso 0.3»
**Resultado:** `protocol/supuestos.md` (S1–S10 desde `context/analisis-inicial.md` §4 y §5.1, actualizados
con ADR-001 a ADR-004) y `protocol/desviaciones.md` con DV-01.
**Revisión humana:** pendiente (revisión del PR y confirmación del cierre de T-02 y de la etapa 0).
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-02 en
la bitácora.

## 2026-11-21 — Inventario del material con fotos (T-03, paso 1.0)
**Modelo:** Claude Opus 5.5
**Prompt:** «crea una carpeta donde te adjuntare fotos de todo lo que tengo, asi tambien creamos como un
"inventario" y me ayudas a conocer bien que es cada cosa y sus especificaciones»; después, respuestas del
alumno sobre la alimentación (desde la Mac), la carcasa (metálica, entregada como disipador), el cable con
interruptor y el multímetro.
**Resultado:** identificación de cada pieza con explicación de su papel en el experimento,
`hardware/inventario.md`, fotos limpias de metadatos con `hardware/limpiar_foto.swift` y actualización de
S4, S5 y S6.
**Revisión humana:** el alumno corrigió y completó la identificación (carcasa metálica, extremos del cable
con interruptor, origen del material); revisión del inventario pendiente en el PR.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-03 en
la bitácora.

## 2026-11-21 — Medidor, cable y computadora externa (T-03)
**Modelo:** Claude Opus 5.5
**Prompt:** «no puedo conseguir un medidor USB, en el caso de que en los proximos dias lo haga te lo
comento, el cable si lleva datos, tengo un macbook pro m4 con 24gb de ram, el adaptador es de tipo a c a
tres conexciones, USB, mircro-sd, SD. No se si entendi mal, pero la rasp no tiene puero usb solo dos
micro-USB»
**Resultado:** aclaración de los dos micro-USB de la Pi; inventario con HW-09 (Mac) y la cadena de
conexión; M5 excluida como DV-02 (D-30), con las columnas del CSV verificadas en el playbook §12.2.
**Revisión humana:** el alumno detectó la ambigüedad «puerto USB» y aportó los datos del material.

## 2026-11-21 — Medidor de energía, mensaje al profesor y análisis de la etapa 1 (T-13)
**Modelo:** Claude Opus 5.5 (con búsqueda web)
**Prompt:** «no es posible medir la energia de otra manera?», «busca en linea el mejor modelo calidad
precio que pueda comprar aqui en mexico», «antes de ver si comprarlo dame un mensaje para enviarselo al
profesor…», «sigue con el análisis de la etapa 1» y, sobre los candidatos, «investiga y confirmas si son
las mejores opciones, ademas justifica el por que».
**Resultado:** comparación de alternativas para medir energía (solo un medidor con registro cumple §10);
recomendación del FNIRSI FNB58 con precios en México y la advertencia de que su registro en macOS no está
documentado; mensaje al profesor apoyado en que M5 es condicional en el playbook; `context/etapas/etapa-1.md`
con candidatos investigados y corrección de la justificación de Ubuntu.
**Revisión humana:** el alumno pidió investigar y justificar los candidatos antes de aceptarlos; eligió
Wi-Fi, hotspot y 3 arranques, y confirmó los candidatos.

## 2026-11-21 — Paso 1.1: investigación del sistema operativo (T-13)
**Modelo:** Claude Opus 5.5 (con búsqueda web)
**Prompt:** «ya fusioné el PR, sigue con el paso 1.1»
**Resultado:** `protocol/sistema-operativo.md` §1–§5 con fuentes oficiales y secundarias marcadas; los
datos no confirmados quedan como «a verificar en la Pi» con su comando.
**Revisión humana:** pendiente (revisión del PR).
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-13 en
la bitácora.

## 2026-11-26 — Inicio de la etapa 2 e inventario (T-03)

**Modelo:** GPT-6 (Codex, identificador exacto sin confirmar).
**Prompt:** «aprobamos», en respuesta al plan de la etapa 2 y la propuesta de empezar por el paso 2.1.
**Resultado:** Se completaron los datos observables de la Mac y la microSD en `hardware/inventario.md`.
Se guardaron los parámetros en `hardware/microsd.fio` y el resultado crudo de la prueba de E/S en
`results/raw/analisis/microsd/edge-a-20261126/`.
**Revisión humana:** Plan aprobado. Al recibir la prueba el alumno indicó «continuamos» y se tomó
como visto bueno para pasar al acceso SSH.

## 2026-11-26 — Alias SSH de Raspberry A (T-03, paso 2.2)

**Modelo:** GPT-6 (Codex, identificador exacto sin confirmar).
**Prompt:** «continuamos», en respuesta a los resultados del paso 2.1 y a la propuesta de configurar `ssh edge-a`.
**Resultado:** Se configuró el alias en la Mac y se comprobó la identidad de la Pi y el acceso con
`sudo -n`. La recuperación si cambia la IP quedó en `hardware/README.md`.
**Revisión humana:** El alumno indicó «revisado, continua» y aprobó pasar al inventario automático.

## 2026-11-26 — Inventario automático de Raspberry A (T-03, paso 2.3)

**Modelo:** GPT-6 (Codex, identificador exacto sin confirmar).
**Prompt:** «revisado, continua», después de comprobar el acceso SSH del paso 2.2.
**Resultado:** Se creó y ejecutó `hardware/inventario.sh` en Raspberry A y se validaron las capturas
`hardware/edge-a.json` y `hardware/edge-a.txt`. Se actualizó la evidencia de S3.
**Revisión humana:** Acceso SSH e inventario automático revisados por el alumno en sus respectivos pasos.

## 2026-11-21 — Paso 1.2: protocolo y script de medición (T-13)
**Modelo:** Claude Opus 5.5
**Prompt:** «ya fusioné el PR, sigue con el paso 1.2»; después, «sí, apruebo el protocolo y D-34, haz los
commits y el PR, de la parte de la temperatura no cuento como medirlo».
**Resultado:** protocolo de medición en reposo y `provision/medir_reposo.sh`, explicados parte por parte
antes de aprobarse; D-34 y D-35.
**Revisión humana:** el alumno revisó y aprobó el protocolo, el script y D-34; indicó que no tiene cómo
medir la temperatura ambiente (D-35).

## 2026-11-26 — Estado del experimento y transición a Codex (T-01, D-36)
**Modelo:** Claude Opus 5.5
**Prompt:** «dime el estado actual del experimento»; después, «ya no tenemos suficiente limite semanal…
quiero continuar con el experimento usando codex, que implicaria esto, hay cosas que actualmente solo tu
sepas, como nuestra metodologia, estado del proyecto o algo asi?» y «hazlo».
**Resultado:** resumen del estado (etapa 1, sigue el paso 1.3); análisis de qué depende de Claude Code
(`CLAUDE.md` no lo lee Codex, comandos y skills de `.claude/`, dos memorias privadas del asistente fuera
del repo); `AGENTS.md`, las memorias pasadas a `CLAUDE.md` y D-36.
**Revisión humana:** pendiente (revisión del PR).
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-01 en
la bitácora.

## 2026-11-26 — Retomar y configurar modelos de Codex (T-01, T-13)
**Modelo:** GPT-6 en Codex, identificador exacto pendiente de verificación.
**Prompt (resumen fiel):** «/retomar» y, después, el alumno aprueba las recomendaciones para 1.3 y pide
selección automática entre GPT-6.2 Sol medio para trabajo diario, Sol alto para análisis y GPT-6.2 Astra
alto para trabajo difícil.
**Resultado:** estado de ramas verificado, perfiles del proyecto en `.codex/`, criterios de selección en
`AGENTS.md` (D-37) y recomendaciones aprobadas registradas en el protocolo (D-38).
**Revisión humana:** el alumno confirmó los perfiles y las recomendaciones para 1.3. Revisión de los
archivos pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-01 y T-13 en
la bitácora.

## 2026-11-26 — Medición de Ubuntu (T-13)

**Modelo:** Codex (identificador de la intervención original sin confirmar).
**Prompt:** «Pausar APT en las tres corridas y documentar el ajuste (recomendado)»
**Resultado:** D-39 y protocol/bitacora.md documentan las condiciones de medición.
**Revisión humana:** El alumno eligió el ajuste.

## 2026-11-26 — Elección del sistema (T-13)

**Modelo:** Codex (identificador de la intervención original sin confirmar).
**Prompt:** «nos arriesgamos con DietPi, es bastante digerencia de memoria disponible»
**Resultado:** ADR-005 recoge la elección tras comparar los nueve arranques.
**Revisión humana:** El alumno eligió DietPi.

## 2026-11-26 — Verificación del arranque (T-13)

**Modelo:** Codex (identificador de la intervención original sin confirmar).
**Prompt:** «ya esta en la rasp la memoria, de momento solo quiero que verifiques la instalacion, no hagas pruebas ya que haremos /cerrar una vez verifiques»
**Resultado:** Arranque verificado y estado del asistente inicial registrado en protocol/bitacora.md.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-13 en
la bitácora.

## 2026-11-26 — Reanudación de la configuración inicial de DietPi (T-13)

**Modelo:** GPT-6 (Codex, identificador exacto sin confirmar).
**Prompt:** «continuamos», en respuesta a la propuesta de empezar por el asistente inicial.
**Resultado:** Tras recuperar la conexión al hotspot, se completó la expansión de ext4 y la instalación mínima de DietPi 10.9.3. Se verificaron la etapa 2 y los ajustes frente a la referencia. El intercambio está desactivado y su comparación queda pendiente. Evidencia en `protocol/bitacora.md`.
**Revisión humana:** El alumno confirmó la reconexión e introdujo las contraseñas en la terminal. Auditoría de la configuración pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-13 en
la bitácora.

## 2026-11-26 — Línea base de DietPi sin intercambio (T-13, A-03)

**Modelo:** GPT-6 (Codex, identificador exacto sin confirmar).
**Prompt:** El alumno preguntó cómo afectaría el intercambio a las pruebas según el playbook y el análisis del proyecto (resumen). Respondió «continua entonces» a la propuesta de mantenerlo desactivado por ahora.
**Resultado:** Se registró la condición sin intercambio (D-41) y se validaron 120 muestras de la línea base en `results/raw/analisis/so/ajustes/dietpi-sin-swap/dietpi-arranque1/`. Se documentó el resultado en `protocol/bitacora.md`.
**Revisión humana:** El alumno aceptó continuar con esa condición. Al recibir los resultados, indicó «continuamos» y se tomó como visto bueno para preparar la etapa 2. El alumno aprobó `context/etapas/etapa-2.md` (D-18) con «aprobamos».

## 2026-11-26 — Telemetría de Raspberry A (T-08, paso 2.4)

**Modelo:** GPT-6 (Codex, identificador exacto sin confirmar).
**Prompt:** «revisado, continua».
**Resultado:** Se registró la revisión del inventario y se comparó el muestreador a 1 Hz con el
reposo y con vmstat. Método y archivos de la prueba en `telemetry/overhead.md`.
**Revisión humana:** Inventario del paso 2.3 revisado. El alumno revisó también el muestreador y después solicitó el paso 2.5.

## 2026-11-26 — Inicio de la comparación de enlaces (T-08, paso 2.5)

**Modelo:** gpt-6.2-sol (Codex).
**Prompt:** «continuamos con el pas 2.5».
**Resultado:** Medición de red, copia, reloj y alimentación por hotspot. Diagnóstico de
Ethernet por USB descrito en `telemetry/conexion.md`.
**Revisión humana:** El alumno confirmó el montaje físico y que no vio un aviso de conexión
USB en la Mac. Revisión de resultados pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-08 en
la bitácora.

## 2026-11-26 — Corrección del montaje USB (T-08, paso 2.5)

**Modelo:** gpt-6.2-sol (Codex).
**Prompt (resumen):** El alumno tiene otro cable y confirmó que el cortacorriente HW-05 estaba
entre el cable de la Mac y la Pi. Preguntó si podía afectar la conexión.
**Resultado:** Se corrigió el montaje registrado y se documentó la prueba directa como diagnóstico.
**Revisión humana:** El alumno confirmó la presencia de HW-05. Prueba directa pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-08 en
la bitácora.

## 2026-11-26 — Comparación con cable directo (T-08, paso 2.5)

**Modelo:** gpt-6.2-sol (Codex).
**Prompt:** «ya esta conectado directamente».
**Resultado:** La Mac enumeró la Pi sin HW-05. Se verificó SSH por USB y se midieron ambos
enlaces con el mismo cable y alimentación. Los datos quedaron en `telemetry/conexion.md`.
**Revisión humana:** El alumno realizó el cambio físico. Comparación pendiente de revisión.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-08 en
la bitácora.

## 2026-11-26 — Fase 0 por USB sin depender del hotspot (T-08, paso 2.6)

**Modelo:** gpt-6.2-sol (Codex).
**Prompt:** «continuamos, una aclaracion se me complica mantener la conexion por el hostpot,
no podemos no usarlo?».
**Resultado:** Se comprobó Ethernet USB tras reiniciar y con Wi-Fi de la Pi desactivado.
Se capturaron y verificaron 602 muestras de reposo por USB sin motor.
**Revisión humana:** El alumno confirmó la revisión de la Fase 0.

## 2026-11-27 — Integración y cierre de sesión (T-03, T-08, T-13)

**Modelo:** gpt-6.2-sol (Codex).
**Prompt (resumen):** El alumno pidió ordenar los cambios en commits, subir las ramas,
abrir el PR final y ejecutar `/cerrar`.
**Resultado:** Los PR #15 a #21 quedaron fusionados. Se verificaron los hashes y el
resumen de Fase 0, y se actualizaron los archivos locales de continuidad.
**Revisión humana:** El alumno revisó la Fase 0 y fusionó los PR.

## 2026-11-27 — Retomar y auditar la etapa 2 (T-03, T-08)

**Modelo:** GPT-6 (Codex), identificador exacto del hilo sin confirmar.
**Prompt:** «/retomar». El alumno confirmó después iniciar la auditoría con «confirmo».
**Resultado:** Se verificaron la rama y los PR, los criterios de la etapa 2, el SHA-256 del CSV
y el resumen de Fase 0. Se presentaron el alcance y las preguntas «Para defender».
**Revisión humana:** El alumno confirmó que se registrara el cierre de la etapa 2 para Raspberry A.

## 2026-11-27 — Cerrar la etapa 2 y preparar la etapa 3 (T-03, T-08, T-04, T-14)

**Modelo:** GPT-6 (Codex), identificador exacto del hilo sin confirmar. Revisión técnica por
el subagente `analisis` en GPT-6.2 Sol (`gpt-6.2-sol`, esfuerzo `high`).
**Prompt:** «confirmo, seguimos».
**Resultado:** Cierre de la etapa 2 y T-03 en `context/kg.json` y `protocol/bitacora.md`.
Propuesta de factibilidad en `context/etapas/etapa-3.md`. T-08 quedó en curso para el piloto (D-42).
**Revisión humana:** El alumno confirmó el cierre de etapa 2. Aprobación de la etapa 3 pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-03, T-04, T-08 y T-14 en
la bitácora.

## 2026-11-27 — Aprobación de la etapa 3 e investigación de MongoDB (T-14, paso 3.1)

**Modelo:** GPT-6 (Codex), identificador exacto del hilo sin confirmar. Revisión de fuentes por un
subagente de análisis GPT-6.2 Sol (`gpt-6.2-sol`, esfuerzo `high`).
**Prompt:** «apruebo», en respuesta al plan de la etapa 3 y al inicio de 3.1.
**Resultado:** `protocol/mongodb-opciones.md` con fuentes, dependencias y recomendación para el
ensayo en Raspberry A. Aprobación del plan registrada en `context/etapas/etapa-3.md` y la bitácora.
**Revisión humana:** El alumno aprobó el plan. La revisión de 3.1 y la autorización del ensayo
de los candidatos quedan pendientes.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-14 en
la bitácora.

## 2026-11-27 — Validación de alternativas de la etapa 3 (T-14)

**Modelo:** GPT-6.2 Astra en Codex, con revisión técnica de GPT-6.2 Sol.
**Prompt:** «valida la investigacion que se realizo para la etapa 3 y si son las mejores opciones».
**Resultado:** Auditoría documental e inspección estática registradas en `protocol/mongodb-opciones.md`.
**Revisión humana:** Pendiente para este dictamen.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-14 en
la bitácora.

## 2026-11-27 — Probar candidatos de MongoDB en Raspberry A (T-14, paso 3.2)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «continuamos», tras revisar el orden propuesto de los candidatos.
**Resultado:** Ensayo en Raspberry A de 9.0.8 oficial y 7.0.40 comunitario. Evidencia en
`results/raw/analisis/mongodb/edge-a-20261127/` y registro en `protocol/factibilidad.md`.
**Revisión humana:** El alumno reconectó la Pi y habilitó el hotspot. Revisión del resultado pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-14 en
la bitácora.

## 2026-11-27 — Resolver la versión de MongoDB (T-14, paso 3.3)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «ya comprendi, entonces continuemos, lo siguiente ya lo puedes hacer por usb».
**Resultado:** Se registró D-44 con ADR-006 y se verificó el estado del enlace USB.
**Revisión humana:** El alumno pidió continuar tras revisar los resultados y la recomendación.

## 2026-11-27 — Recuperar Ethernet USB en Raspberry A (T-14)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «resolvamos la conexion por usb antes de comenzar».
**Resultado:** Se recuperó SSH por Ethernet USB desde el hotspot y se verificaron
transferencias en ambos sentidos. El procedimiento quedó en `telemetry/conexion.md`.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-14 en
la bitácora.

## 2026-11-27 — Iniciar las sondas de Q1 y Q2 por USB (T-14)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «iniciamos», tras recuperar Ethernet USB para probar Q1 y Q2 antes de PostgreSQL.
**Resultado:** Sondas reproducibles y evidencia en `results/raw/analisis/mongodb/q1-q2-edge-a-20261127/`.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-14 en
la bitácora.

## 2026-11-27 — Preparar PostgreSQL para Raspberry A (A-08, paso 3.5)

**Modelo:** GPT-6.2 Sol en Codex, con revisión de fuentes por GPT-6.2 Sol de esfuerzo alto.
**Prompt:** «continuamos», después de las pruebas preliminares de Q1 y Q2 en MongoDB.
**Resultado:** Comparación Debian y PGDG, comprobación de APT por USB y presupuesto
de memoria propuesto en `protocol/postgresql-opciones.md`.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno aprobó PostgreSQL para el piloto con D-45, fusionó los PR de este
trabajo y confirmó el cierre de T-04 en la bitácora.

## 2026-11-27 — Segunda verificación de PostgreSQL (T-04)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «de nuevo verifica si si es la mejor opcion de postgres».
**Resultado:** Candidato reconfirmado por USB y criterios de comparación con 18 y 19 en
`protocol/postgresql-opciones.md`.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-04 en
la bitácora.

## 2026-11-27 — Factibilidad de PostgreSQL por USB (T-04, paso 3.6)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «correcto, continuamos», tras la segunda validación de PostgreSQL 17.12.
**Resultado:** Lote ARM64 verificado y transferido por USB. Instalación interrumpida
durante el desempaquetado. Sondas y configuración preparadas en `provision/postgres/`.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-04 en
la bitácora.

## 2026-11-27 — Recuperar y comprobar PostgreSQL (T-04, paso 3.6)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «peudes comprobar de nuevo».
**Resultado:** Se recuperó SSH por USB, se completó la instalación y se verificaron
persistencia, Q1, Q2 y telemetría. La evidencia queda en
`results/raw/factibilidad/postgres/edge-a-20261127/` y la propuesta en ADR-007.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-04 en
la bitácora.

## 2026-11-27 — Aprobación de A-08 y publicación de cambios

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «revisado, recuerda que debemos ir haciendo los commits y los pushs y prs, continuamos».
**Resultado:** Cierre formal de A-08, registro de D-45 y preparación de ramas y PR
para la etapa 2 y la evidencia acumulada de la etapa 3.
**Revisión humana:** El alumno confirmó la revisión de PostgreSQL 17.12 para el piloto.

## 2026-11-27 — Auditoría de MongoDB para T-04

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Continuar tras revisar PostgreSQL y publicar commits y PR.
**Resultado:** Se comprobó la integridad de las capturas de MongoDB y la limpieza
por USB. Quedó identificado el trabajo de aprovisionamiento en `provision/mongo/`.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-04 en
la bitácora.

## 2026-11-27 — Fusionar PR y reproducir el ciclo de MongoDB

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «fusiona los prs y continuamos».
**Resultado:** PR #22 a #25 fusionados y ciclo de MongoDB probado por USB.
Se versionaron el montaje, la configuración, la prueba de humo y la limpieza.
**Revisión humana:** Pendiente para el paso 3.7.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-04 en
la bitácora.

## 2026-11-27 — Revisar factibilidad y preparar la etapa 4

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica del subagente `analisis`.
**Prompt:** «revisado, continuamos», después del paso 3.7 de MongoDB.
**Resultado:** Verificación del PR #26 y los hashes. Registro de la revisión de
3.7 y propuesta de plan para dataset y consultas.
**Revisión humana:** El alumno confirmó la revisión de 3.7. Revisión del plan
de la etapa 4 pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-04, T-14, T-06 y T-07 en
la bitácora.

## 2026-11-27 — Cotejar la etapa 4 con el playbook (T-06, T-07)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «para esta etapa valida con el playbook segun lo solicitado».
**Resultado:** Tabla de requisitos y evidencias previstas en el plan. Se
incorporó el promedio a Q1 y se precisaron Q2, los manifiestos y la validación
entre motores.
**Revisión humana:** Pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-06 y T-07 en
la bitácora.

## 2026-11-27 — Analizar subconjuntos progresivos (T-06, paso 4.1)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica del subagente `analisis`.
**Prompt (resumen):** El alumno confirmó que fusionó el PR #27 y pidió avanzar.
**Resultado:** Cierre de factibilidad y ADR-008 propuesto con método de selección,
periodo, orden de carga y controles de reproducibilidad.
**Revisión humana:** Fusión del plan confirmada por el alumno. A-09 queda para revisión.

## 2026-11-27 — Aprobar A-09 e iniciar el generador (T-06)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «revisado y aprobado», en respuesta a la propuesta de A-09.
**Resultado:** Aprobación registrada como D-46 en ADR-008 y el grafo.
**Revisión humana:** El alumno aprobó el diseño de 4.1.

**Implementación 4.2:** Se escribió el generador de visitas y se verificaron
dos ejecuciones completas y una exportación selectiva. Los manifiestos de
referencia se conservan en `dataset/manifiestos/`. Revisión humana de 4.2 pendiente.

## 2026-11-27 — Analizar el Top-1000 de Q2 (T-07, paso 4.3)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica del subagente `analisis`.
**Prompt:** «revisado, continuamos», después del generador.
**Resultado:** Recuento del dataset, contraste de alternativas y ADR-009 propuesto.
**Revisión humana:** El alumno confirmó el paso 4.2. A-10 queda para revisión.

## 2026-11-27 — Aprobar A-10 e implementar Q1 y Q2 (T-06, T-07)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica del subagente `analisis`.
**Prompt:** «aprobado», tras la propuesta de mantener Top-1000, y «a que esperamos».
**Resultado:** D-47 registrada. Se implementaron carga, equivalencia, consultas
y validación contra el manifiesto. El caso de fronteras se comprobó en ambos
motores en Raspberry A por USB.
**Revisión humana:** A-10 aprobada. Paso 4.4 pendiente de revisión.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-06 y T-07 en
la bitácora.

## 2026-11-27 — Verificar Q1 y Q2 con los tamaños formales (T-06, T-07, paso 4.5)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «revisado, puedes seguir, dime cuento estimas de tiempo para el siguiente paso».
**Resultado:** Estimación inicial de 8–12 minutos. Carga y cotejo de hashes
y resultados en los cinco tamaños en Raspberry A. Se guardaron planes,
configuración, almacenamiento y verificación de limpieza.
**Revisión humana:** El alumno confirmó 4.4. Queda para revisión 4.5 y el cierre de la etapa.

## 2026-11-27 — Investigar el apagado entre corridas y preparar la etapa 5 (A-11)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica del subagente `analisis`.
**Prompt (resumen):** El alumno confirmó la fusión del PR #32 y pidió investigar
si apagar la Pi diez segundos beneficia las pruebas y cuántos pasos quedan
antes de la matriz final.
**Resultado:** Cierre de la etapa 4, contraste con fuentes primarias y propuesta
de la etapa 5. Quedan 5.1, 5.2 y 5.3 antes de la matriz.
**Revisión humana:** Etapa 4 revisada. Plan de etapa 5 pendiente.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-09 en
la bitácora.

## 2026-11-27 — Implementar y probar el runner mínimo (T-09, paso 5.1)

**Modelo:** GPT-6.2 Sol en Codex. Revisión técnica de solo lectura por
`diagnostico`, GPT-6.2 Astra con esfuerzo alto.
**Prompt:** «revisado, continuamos», después del plan del piloto.
**Resultado:** Primera corrida instrumental desde la Mac en Raspberry A
por USB con Q1 y telemetría alineada. Cabecera y métricas cotejadas contra
el playbook y las series crudas.
**Revisión humana:** Plan aprobado. Implementación de 5.1 para revisión.

## 2026-11-27 — Estimar la duración de la prueba final y cerrar la sesión (T-09, etapa 6)

**Modelo:** Claude Sonnet 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal, tres mensajes):** «cuanto tiempo estimas que tardara la prueba final?»; «tienes
conocimiento del estado actual para poder hacer /cerrar»; «hazlo».
**Resultado:** Estimación de la matriz por escenarios (≈ 7.5 h a 35 h por Raspberry, según el ciclo que
fije el piloto; supuestos del asistente, sin medición propia). Al preguntar por el cierre se comprobó
que el HANDOFF estaba desfasado: el repositorio iba en la etapa 5 (PR #34 abierto) y la estimación inicial
había partido del HANDOFF viejo, que daba por pendientes las etapas 3 y 4. Se reconstruyó el estado con
`git`, `gh` y `context/kg.json`, y se reescribieron `HANDOFF.md` y `HISTORIAL.md` (locales) más la
bitácora. No se modificó código ni resultados y no se hizo commit.
**Revisión humana:** Pendiente. El alumno debe contrastar la estimación con el piloto (A-11) y revisar el
HANDOFF reconstruido.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-09 en
la bitácora.

## 2026-11-27 — Concurrencia y recuperación del runner (T-09, paso 5.2)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica de solo lectura de
`diagnostico` en GPT-6.2 Astra con esfuerzo alto.
**Prompt:** «continuamos», tras el runner mínimo. El alumno también pidió
volver a comprobar USB y ofreció el hotspot como respaldo.
**Resultado:** USB recuperado. Campaña de 1, 2 y 5 clientes con interrupción
real del túnel de datos, recuperación y prueba de relanzamiento sin duplicados.
**Revisión humana:** Paso 5.2 pendiente de revisión.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-09 en
la bitácora.

## 2026-11-27 — Ejecutar el piloto y proponer la matriz (T-08, T-09, A-11)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica de solo lectura
de `diagnostico` en GPT-6.2 Astra con esfuerzo alto.
**Prompt:** «revisado, continua», después de la prueba de recuperación.
**Resultado:** Piloto de ambos motores por USB, con 48 corridas válidas
y medición directa del costo del muestreador. Propuesta registrada en ADR-010.
**Revisión humana:** Paso 5.2 revisado. Piloto y A-11 pendientes de revisión.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-08 y T-09 en
la bitácora.

## 2026-11-27 — Validación de la propuesta de matriz (A-11)

**Modelo:** GPT-6.2 Sol en Codex, con revisión de `diagnostico` en
GPT-6.2 Astra con esfuerzo alto.
**Prompt:** «valida si ya estamos listos para la matriz final, si las afirmaciones son correctas».
**Resultado:** Se reprodujo el resumen del piloto, se auditaron las 48 corridas
y se cotejó la matriz propuesta con el playbook y la configuración del runner.
**Revisión humana:** El alumno indicó continuar en el mensaje siguiente.

## 2026-11-27 — Cierre de A-11 y plan de la etapa 6

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica de `analisis`
en GPT-6.2 Sol con esfuerzo alto.
**Prompt:** «continuamos», tras validar el piloto y los requisitos de la matriz.
**Resultado:** Se registró D-48 y se preparó `context/etapas/etapa-6.md` en
`538b0b7`. El plan incluye una pausa reanudable tras la primera corrida de
cada celda y el alcance pendiente de A-12.
**Revisión humana:** Se interpretó «continuamos» como aprobación de la recomendación
para Raspberry A. El plan 6.1–6.4 queda para revisión.

## 2026-11-27 — Configuración final y pausa reanudable (D-48, 6.1)

**Modelo:** GPT-6.2 Sol en Codex, con revisión técnica de `diagnostico`
en GPT-6.2 Astra con esfuerzo alto.
**Prompt:** «revisado, continua», tras el plan de etapa 6.
**Resultado:** Configuración final y coordinación en `400f383`. Se probó
el punto de entrada de la matriz con carga simulada y se verificaron
16 celdas, 80 repeticiones, la pausa y la recuperación sin duplicados.
**Revisión humana:** Plan revisado y fusionado. Configuración y pausa
pendientes de revisión antes de ejecutar la matriz.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-09 en
la bitácora.

## 2026-11-27 — Primera repetición de la matriz final (6.1)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «listo, resueltas mis dudas, podemos continuar».
**Resultado:** Se montó MongoDB 7.0.40 en Raspberry A y se verificó la
primera repetición de Q1 con 1 000 visitas. Crudos en el commit
`a475c0f`. El runner alcanzó la primera pausa con el intento válido
persistido.
**Revisión humana:** Configuración revisada y PR #38 fusionado.
Primera corrida física pendiente de revisión del alumno.
**Cierre (2026-11-28):** el alumno fusionó los PR de este trabajo y confirmó el cierre de T-09 en
la bitácora.

## 2026-11-28 — Cierre del extra de capacidad (T-10)

**Modelo:** GPT-6.2 Astra en Codex.
**Prompt:** «continuamos», tras el cierre de las mediciones y la estimación del trabajo para publicar el anexo.
**Resultado:** Anexo, tablas por condición y curvas reproducibles en `report/anexo-capacidad.md`, con revisión independiente de límites y conteos.
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Ensayo de presión de memoria (T-10)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Provocar y documentar un posible OOM con un ensayo breve. El alumno aprobó el plan y la escalada propuesta.
**Resultado:** Control y escalada de clientes de Q2 sobre 400 000 visitas, con captura de telemetría y comprobación del contador OOM del kernel. [Anexo](../report/prueba-presion-memoria.md).
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — OOM con carga sintética (T-10)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** «hagamos ese ensayo en busca del OOM como un aporte extra indicando en que punto lo encontramos».
**Resultado:** Medición del OOM global en Raspberry A con una carga sintética. Se conservaron la evidencia del kernel y el intervalo de escalones. [Anexo](../report/oom-sintetico.md).
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Agregación de alta cardinalidad (T-10)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** El alumno pidió terminar el ensayo planteado mientras dormía y dejarlo listo para incorporarlo a los entregables.
**Resultado:** Calibración física y diagnóstico del bloqueo de acceso, con registro de los niveles completados. [Anexo](../report/oom-mongodb.md).
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Reanudar la agregación de MongoDB (T-10)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Reconexión de la Raspberry y autorización para comenzar de nuevo si hacía falta.
**Resultado:** Se recuperó la conexión tras el reinicio y se reanudó desde el último prefijo válido. La prueba continua volvió a perder telemetría y acceso, con causa pendiente de corroborar. [Anexo](../report/oom-mongodb.md).
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Ensayo comparativo de presión de memoria (T-10)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Ejecutar de principio a fin la repetición de MongoDB y el ensayo equivalente de PostgreSQL.
**Resultado:** Se conservaron los escalones medidos de MongoDB y el diagnóstico de la interrupción. Se ejecutaron el perfil original y el perfil de presión de PostgreSQL. El kernel confirmó un OOM del segundo perfil. [Anexo comparativo](../report/oom-comparativo.md).
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Búsqueda de OOM de MongoDB con netconsole (T-10)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Ejecutar el nuevo plan y resolver de forma autónoma si se pierde SSH.
**Resultado:** Se probó la captura por netconsole y se ejecutaron el control y el primer escalón de dos clientes. [Anexo](../report/oom-mongodb-verificado.md).
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Reporte V1 (T-11)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Continuar desde el plan local con el reporte V1 de Raspberry A.
**Resultado:** Fuente LaTeX, PDF para revisión, tablas y figuras regenerables
y cotejo técnico de resultados y alcance.
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Revisión del informe con el antecedente (T-11)

**Modelo:** GPT-6.2 Sol en Codex.
**Prompt:** Mejorar el informe de Raspberry A a partir de las fortalezas del
reporte anterior.
**Resultado:** Portada propia, resumen con cifras, preguntas de investigación,
definiciones de métricas, tabla de planes, recomendaciones vinculadas a
resultados y mapa de evidencia. La fuente y el PDF quedaron en la misma rama
local de revisión.
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Revisión crítica y correcciones del reporte V1 (T-11)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal, dos mensajes):** «necestio que revices el documento final, lo corrobores y
cuestiones, despues de eso, por que tenemos otra carpeta solo para el reporte V1?»; «sí, aplica las
correcciones una por una, y limpiemos el repo, no hemos realizado commits ni prs».
**Resultado:** Se regeneraron las tablas y el consolidado (idénticos a los versionados) y se cotejaron
las cifras con los crudos. Se identificaron nueve problemas y se corrigieron en commits separados:
ocupación de MongoDB previa al checkpoint (D-50), límites de volumen de ambos motores fijados por el
plazo de 5 s, alcance del OOM de MongoDB, cifras escritas a mano, indicador de firmware de las 80
corridas, hipótesis sobre las escrituras de PostgreSQL Q1, ejemplo de viabilidad que mezclaba Q1 y Q2,
falta de Raspberry B en M4 y saturación de MongoDB Q2. La revisión de la figura térmica mostró que las
«caídas» de frecuencia de Q2 eran variaciones de milésimas de MHz y se igualó la escala. La carpeta
`EDGE-DB-reporte-v1` era un worktree creado por Codex; se commiteó su contenido y se retiraron ese
worktree y nueve más de `/tmp`, todos con ramas ya fusionadas.
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.

## 2026-11-28 — Huecos del reporte V1 sin acceso a la Pi (T-11)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal, varios mensajes):** «no quiero que dejemos huecos en el reporte, por ejemplo el de
ocupacion de mongoDB tras un checkpoint no quiero que tengamos algo en el reporte como no medido, dime si
esto quedara asi, si afecta o si solo era extra. Por parte de la Rasp B, se dejo en claro que en el
reporte solo se debe aclarar la utilizada»; «Línea 269: el profesor indico que esa medicion la realizara
el aparte»; «en el resumen del reporte dice "Se caracterizó la capacidad de Raspberry A" alguien que lea
el reporte no sabra que es la RaspBerry A, evalua como tomamos esto en el reporte completo»; «el profesor
debe saber que esta es la Pi A, en donde podemos agregar esa especificacion?».
**Resultado:** La ocupación de MongoDB tras sincronizar ya existía en la validación del paso 4.5, con los
mismos subconjuntos que la matriz. El reporte la compara entre motores (D-51, PR #85). La fila M4 describe
solo la placa usada y A-12 se cerró como fuera de alcance (D-52, PR #86). Se quitó la frase del
gobernador de frecuencia (D-53, PR #87). La etiqueta «Raspberry A» se sustituyó por «la placa», y la
sección 2 la identifica una vez como la Raspberry A del playbook entregada por el profesor (D-54,
PR #88). Cada cambio pasó por una auditoría de afirmaciones con las instrucciones de `auditor-reporte`.
**Revisión humana:** el alumno aprobó cada cambio y fusionó los PR #85 a #88.

## 2026-11-28 — Revisión externa del reporte V1 con otra IA (T-11)

**Modelo:** revisión externa hecha por el alumno con ChatGPT (OpenAI), sin versión registrada. Las
correcciones se hicieron con Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (resumen fiel):** el alumno pidió a ChatGPT que explicara de qué trata el reporte y señalara
incoherencias. Pegó su respuesta y pidió evaluarla; después escribió «apruebo todo, sube la rama y haz el
pr».
**Resultado:** Se contrastó cada observación con el reporte y los datos. Sin acceso a la Pi, se atendieron
con evidencia existente (D-55). Con la telemetría del ensayo de capacidad se acotó el salto de PostgreSQL
Q2 entre 50 000 y 100 000 visitas: sin límite de memoria ni de microSD y con la CPU de un núcleo. Se
compararon las corridas de la campaña excluida con la matriz final y no resultaron más rápidas. También
se precisó el evento de referencia del OOM de MongoDB en el resumen, se aclararon RSS y las ventanas, y
se agregaron el objetivo y un glosario. Las escrituras de PostgreSQL Q1, la comparación de sistemas
operativos y el efecto del disipador siguen como límites declarados. No se agregaron hipótesis formal
ni marco teórico porque las instrucciones del profesor no los piden.
**Revisión humana:** el alumno revisó el reporte final y confirmó el cierre de T-10 y T-11 el
2026-11-28.
## 2026-11-28 — Cierre de T-10 y T-11 y presentación del repositorio (T-11)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal, varios mensajes):** «quiero que prepares el repositorio, que se vea profesional para la
entrega, un buen readme, etc etc, despues lo haremos publico»; «ya revisé el reporte, cerremos T-10 y
T-11»; «apruebo las preguntas, regístralas y haz el pr».
**Resultado:** Revisión previa a la publicación (gitleaks sin hallazgos en el historial, sin rutas
personales ni GPS en las fotos), README nuevo, licencias MIT y CC BY 4.0, `CITATION.cff` y limpieza de
las ramas fusionadas (D-56, PR #90). Se verificaron los criterios de cierre de T-10 y T-11: todo se
regeneró desde `develop` sin diferencias. El cierre quedó en la bitácora con seis preguntas «Para
defender».
**Revisión humana:** el alumno eligió la licencia, el tratamiento del material de terceros y el momento
del release; aprobó las preguntas «Para defender» y confirmó el cierre.

## 2026-11-28 — Runbook sin acceso a la Pi (T-12, D-57)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code), con agentes sin contexto para las
lecturas en frío.
**Prompt (literal, varios mensajes):** «sigamos con T-12»; «apruebo la opción A y el plan»; «apruebo el
enfoque, reescribe el runbook»; «apruebo el cierre y las preguntas, haz el pr».
**Resultado:** Análisis y D-57; `protocol/runbook-dia-pi.md` con ocho fases, cada paso con su
evidencia; verificación de comandos en la Mac y tres lecturas en frío, que pasaron de 21 preguntas
abiertas a ninguna bloqueante. La verificación encontró dos errores del runbook (nombres de paquetes y
`%` del alias SSH) y dos limitaciones del repositorio, que quedaron declaradas.
**Revisión humana:** el alumno aprobó la opción A, el borrador, el enfoque de la reescritura, el cierre y
las preguntas «Para defender».

## 2026-11-28 — Cierre de T-04 y T-13 (D-58, D-59, D-60)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal, varios mensajes):** «sigamos con T-04 y T-13»; «apruebo la opción A»; «apruebo las
decisiones y las preguntas, haz el pr».
**Resultado:** Se contrastaron los criterios de T-04 y T-13 con la evidencia. Las dos se cerraron con la
desviación declarada (D-58), se registró la política del SO aplicada en la matriz (D-59, cierra A-03) y
el motor alternativo quedó fuera del alcance (D-60, cierra A-07). La bitácora recibió seis preguntas
«Para defender».
**Revisión humana:** el alumno aprobó la opción de cierre, las tres decisiones y las seis preguntas.

## 2026-11-28 — Cierre de las revisiones humanas pendientes del registro (T-11)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (resumen fiel):** el alumno eligió resolver con una nota de cierre factual las 35 entradas del
16 al 27 de noviembre cuya revisión humana seguía pendiente.
**Resultado:** Se conservó el texto original de cada entrada y se agregó una nota «Cierre (2026-11-28)»
con hechos verificables. Los 93 PR fusionados del repositorio los fusionó la cuenta del alumno, y
todas las tareas citadas quedaron cerradas con su confirmación en la bitácora. Las notas no afirman una
revisión línea por línea.
**Revisión humana:** el alumno eligió esta forma de cierre.

## 2026-11-28 — Release v1.0.0 y publicación del repositorio

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal, varios mensajes):** «ya está fusionado» (PR #94 y #95); la descripción del repositorio
«Misma, en inglés»; «yo decidi dejarlo publico»; «/cerrar».
**Resultado:**
- rama `release/1.0.0` con `CITATION.cff` en versión 1.0.0 y `CHANGELOG.md`;
- etiqueta `v1.0.0` sobre `main` e integración de `main` en `develop`;
- descripción y temas del repositorio en GitHub;
- cierre de la sesión: `HANDOFF.md` y `HISTORIAL.md` locales, bitácora y este registro.

**Revisión humana:** el alumno fusionó los PR #95 y #96, eligió la descripción en inglés y decidió hacer
público el repositorio.

## 2026-11-28 — CSV único de mediciones para la entrega (T-10, D-61)

**Modelo:** Claude Opus 5.5 en Claude Code (extensión de VS Code).
**Prompt (literal):** «cuales seran los entregables en classroom, ya fusione, tenemos algun csv para
entregar»; después eligió generar un CSV único.
**Resultado:** `runner/exportar_csv.py` y `results/processed/edge-a-20261127-v2.csv`: 80 filas y 35
columnas, idénticas a los ocho `matriz.csv` de origen y reproducibles.
**Revisión humana:** el alumno eligió la opción del CSV único; falta que revise el PR.
