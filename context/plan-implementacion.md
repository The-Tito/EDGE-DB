# Plan de implementación · EDGE-DB

> Fecha: 2026-11-16. Autor del plan: Claude Opus 5.5 (revisado por el alumno). Ejecución: el alumno,
> **paso a paso y con auditoría de cada avance**, con apoyo del asistente (ver `CLAUDE.md` §Trabajo paso
> a paso). Insumos: `protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf` y
> `context/analisis-inicial.md` (supuestos S1–S10 y riesgos). Antecedente: `Anterior experimento/`.

**Meta:** dejar el experimento listo para que, cuando llegue la Raspberry A, solo haya que grabar el SO,
conectarla, correr el piloto, ajustar parámetros y ejecutar la matriz. Todo lo que dependa del hardware
queda **parametrizado**, no adivinado.

---

## 0. Decisiones ya tomadas

| ID | Decisión | Motivo |
|---|---|---|
| D-01 | Esquema lógico de `visitas` (Bariatría): `medicamentos[]` homogéneo, ~3 por visita; `fecha`, `estado`, `resumen.imc` sin índice | Es el antecedente propio; respuesta del profesor del 2026-11-16 («lógico»). Equivalencias con `orders` en `protocol/` |
| D-02 | Datos **generados de nuevo**, no se reutiliza el archivo de 500k | El profesor: «tenemos unos datos, los metemos, consultamos» |
| D-03 | Código **reescrito** para este contexto; el antecedente es referencia de método, no fuente de archivos | Regla de entrega: copias entre entregas invalidan |
| D-04 | Q1 = P15 (medicación crónica por año y fármaco). Q2 = P14 (Top-1000 por IMC de visitas cerradas en un periodo) | Mismas cargas del antecedente, equivalentes a las del playbook |
| D-05 | Un motor instalado a la vez, sin Docker en la Pi (instalación nativa) | Playbook §4, §7 y §10; Docker consume RAM que no hay |
| D-06 | Generador de carga, telemetría externa y resultados en la Mac; en la Pi solo motor + muestreador mínimo | Playbook §10 |
| D-07 | Cifras obtenidas en Docker o QEMU **nunca** se reportan como resultados; se etiquetan `entorno_prueba` | Regla de entrega: resultados falsos invalidan |
| D-08 | Reporte en LaTeX + PDF en `report/`, con tablas y figuras generadas desde los CSV (cero números a mano) | Instrucciones del profesor |

## 1. Estructura del repositorio

Repositorio `EDGE-DB/` (GitHub `The-Tito/EDGE-DB`, privado) dentro de la carpeta del experimento (`Anterior experimento/` queda fuera del repo).

```
EDGE-DB/
├── CLAUDE.md                 reglas para el agente (metodología del alumno)
├── .claude/                  skills, agents, commands, settings (versionado)
├── ia/                       modelos usados, registro de prompts, auditorías de texto IA
├── protocol/                 playbook, supuestos, decisiones (ADR), desviaciones, runbook, bitácora
├── hardware/                 inventario (script + salidas), fotos, microSD
├── provision/                bootstrap de la Pi, instalar/desinstalar/verificar motores
├── dataset/                  generador, manifiestos, hashes (datos fuera de git)
├── workloads/                Q1/Q2 MongoDB y SQL, esquemas, índices, verificador de equivalencia
├── runner/                   orquestador externo, clientes, validación, checkpoints
├── telemetry/                muestreador de la Pi, RTT/reloj, importador del medidor USB
├── results/                  raw/, processed/, figures/ (más entorno_prueba/ separado)
└── report/                   main.tex, generar.py, tablas/, figuras/, main.pdf
```

## 2. Tareas

Cada tarea tiene criterios de cierre verificables. Orden sugerido: T-01 → T-12. Las que dicen
**[Pi]** quedan preparadas pero se cierran con hardware.

### T-01 · Repositorio y metodología
- `git init`, ramas según `CLAUDE.md`, `.gitignore` (datos generados, `.venv`, secretos).
- Hecho el 2026-11-16: playbook, análisis, este plan y la captura del profesor ya están en `protocol/`.
- `ia/modelos.md` (modelo, versión, fecha, tareas), `ia/registro-prompts.md` con lo hecho hasta hoy.
- **Cierre:** repo con estructura §1, primer commit, `ia/` con las entradas desde 2026-11-15.

### T-02 · Protocolo
- `protocol/supuestos.md` (S1–S10 con estado: pendiente/confirmado/refutado y evidencia).
- `protocol/decisiones/ADR-xxx.md` para D-01…D-08 y las que surjan.
- `protocol/desviaciones.md`: diferencias con el playbook (dataset, versión de MongoDB, caché de WiredTiger, tiempos, etc.).
- `protocol/equivalencias-orders.md`: campo a campo y consulta a consulta. **Pasa a la etapa 4 (D-22).**
- `protocol/bitacora.md`: fecha — paso · resultado · decisión · evidencia.
- **Cierre:** cada supuesto tiene dueño y forma de verificarse.

### T-03 · Inventario de hardware **[Pi]**
- `hardware/inventario.sh`: SO, kernel, arquitectura, `lscpu`, `/proc/cpuinfo` (modelo de placa), RAM, swap/zram, `gpu_mem`, microSD (`/sys/block/mmcblk0/device/{name,manfid,oemid,serial}`, tamaño), `vcgencmd` (temp, clock, volts, `get_throttled`), versión de firmware, IP/RSSI de Wi-Fi. Salida JSON + texto.
- Prueba rápida de microSD (lectura/escritura secuencial y aleatoria pequeña) con parámetros fijos.
- **Cierre:** corre en la Raspberry A con todos los campos, incluidos los de `vcgencmd`.

### T-04 · Aprovisionamiento **[Pi]**
- `provision/bootstrap.sh`: hostname por dispositivo (`edge-a`, `edge-b`), llave SSH, `gpu_mem=16`, swap según decisión (por defecto: desactivar swap en microSD y documentar), chrony/NTP, deshabilitar servicios innecesarios, `tmpfs` para telemetría.
- `provision/{mongo,postgres}/instalar.sh`, `desinstalar.sh`, `verificar_limpieza.sh` (sin procesos, servicios, puertos ni paquetes del motor), `configurar.sh` (archivos de configuración versionados: caché de WiredTiger, `shared_buffers`, `work_mem`, paralelismo, escucha en la red).
- Prueba de humo por motor (Fase 1 del playbook): iniciar, insertar, consultar, reiniciar, verificar persistencia, apagar.
- **Cierre:** ciclo completo instalar → humo → desinstalar → limpieza → otro motor, en la Raspberry A, con log exportado a la Mac.
- **Cierre registrado (2026-11-28, D-58):** el ciclo se cumplió en la factibilidad y en la matriz v2;
  `bootstrap.sh` y `configurar.sh` no se escribieron, y sus pasos están en `protocol/runbook-dia-pi.md`.

### T-05 · Pi simulada y factibilidad previa de MongoDB **[descartada]**

> **Descartada el 2026-11-21 (D-28, ADR-004):** con la Raspberry disponible, la factibilidad de MongoDB se
> prueba en el hardware (T-14). El texto original se conserva como registro.
- `simulator/`: contenedor Debian ARM64 (misma base que Raspberry Pi OS fijada), `--memory 512m`, sshd, sin swap. Permite probar provisión, runner y telemetría por SSH igual que en la Pi.
- `simulator/qemu/`: ejecutar `mongod --version` y una prueba de arranque con `qemu-aarch64 -cpu cortex-a53` para: MongoDB 4.4.x oficial, 7.0/8.0 oficial y al menos un build comunitario para Raspberry Pi. Registrar cuál da *Illegal instruction*.
- **Cierre:** tabla de factibilidad previa en `protocol/` marcada como «emulación, a confirmar en hardware».

### T-06 · Dataset
- `dataset/generador.py`: esquema lógico de `visitas` (D-01), semilla fija, tamaños parametrizables (candidatos 1k, 5k, 10k, 25k, 50k). Decidir y documentar cómo se forman los subconjuntos (recomendado: misma distribución, pacientes proporcionales al tamaño, periodo y fecha final fijos).
- Manifiesto por tamaño: documentos, total de medicamentos, bytes JSON, distribución de tamaños, filas que pasan el filtro de Q1, candidatos de Q2, semilla, sha256.
- `dataset/cargar.py`: carga el mismo archivo en el motor activo; registra tamaño almacenado por motor y tiempo de carga.
- **Cierre:** generar dos veces da el mismo sha256; carga verificada en ambos motores en la Raspberry A.

### T-07 · Cargas de trabajo
- `workloads/mongo/q1.json`, `q2.json`, índices, validador; `workloads/postgres/schema.sql`, `q1.sql`, `q2.sql`, índices.
- Controles heredados como **conocimiento** (documentados en ADR): desfase fijo `-06:00`, `::float8`/`::int` (no `numeric`), `NULLS LAST`, desempate por `_id`, fecha ISO UTC en JSONB con índice `COLLATE "C"`, `VACUUM ANALYZE`, estimación de 100 filas de `jsonb_array_elements`.
- `workloads/verificar.py`: ejecuta Q1/Q2 en el motor activo, guarda resultado canónico y su hash; compara entre motores.
- Captura de planes (`explain executionStats` / `EXPLAIN (ANALYZE, BUFFERS)`) por tamaño.
- Revisar compatibilidad de sintaxis con la versión de MongoDB que resulte viable (T-05).
- **Cierre:** resultados idénticos entre motores para cada tamaño.

### T-08 · Telemetría
- `telemetry/muestreador.sh` (en la Pi, sin dependencias, 1 Hz, escribe a `tmpfs`): CPU total y por núcleo (`/proc/stat`), memoria disponible (`/proc/meminfo`), RSS del motor (suma de sus procesos), I/O de `mmcblk0` (`/proc/diskstats`), temperatura, frecuencia ARM, `get_throttled`, OOM (`dmesg`/journal).
- `telemetry/overhead.md`: medición del costo del muestreador en reposo (CPU y RSS).
- `telemetry/red.py`: RTT (ping/TCP al puerto del motor) y desfase de reloj antes de cada corrida.
- `telemetry/energia/`: importador del CSV del medidor USB (si existe) e integración de potencia en el tiempo; energía total e incremental respecto al reposo.
- **Cierre:** en la Raspberry A produce series válidas, incluidos los campos de `vcgencmd`.

### T-09 · Runner
- `runner/` en la Mac: para cada corrida → verificación previa (dispositivo, dataset y hash, temperatura bajo umbral, flags de throttling, memoria libre, RTT, reloj) → iniciar muestreador → warm-up → medición → cooldown → recoger telemetría → validar resultado → escribir fila → respaldar.
- Carga en lazo cerrado, N clientes en procesos separados, una conexión cada uno; percentiles por rango más cercano; latencia medida en el cliente.
- **Todos los tiempos, tamaños, concurrencias y umbrales en un archivo de configuración** (`runner/config.yaml`); los valores de nube no se trasladan.
- Criterios de parada (playbook §11): reinicio, OOM, corrupción, pérdida de conexión, alimentación inestable (bit de bajo voltaje), temperatura no segura. La corrida queda `interrupted` o `failed` con causa.
- Checkpoints: estado de la matriz en disco; relanzar continúa donde se quedó; una repetición no duplica filas.
- CSV con las **35 columnas exactas** del playbook §12.2 (sin agregar ni renombrar); detalles extra en `results/raw/<run_id>/meta.json`.
- **Cierre:** matriz reducida completa en la Raspberry A, con una interrupción provocada (matar SSH) y recuperación.

### T-10 · Análisis
- `runner/consolidar.py` (o `analysis/`): por celda → mediana, IQR, n válidas, corridas fallidas; sin eliminar extremos sin causa documentada.
- Figuras: P95/P99 vs tamaño, throughput vs concurrencia, RSS y memoria disponible, temperatura/frecuencia en el tiempo, I/O, energía (si hay).
- **Cierre:** genera todo desde `results/` del ensayo, sin intervención manual.

### T-11 · Reporte
- `report/main.tex` con: método, hardware, factibilidad, y los **tres niveles** de análisis — exploratorio (qué hay, qué falló, distribuciones), descriptivo (mediana/IQR/n por celda) y diagnóstico (qué recurso explica cada degradación, con evidencia de telemetría y planes). Límites operativos y recomendaciones. Sección de uso de IA.
- `report/generar.py` escribe tablas y copia figuras; compila con Tectonic.
- Texto de resultados **vacío o con marcadores** hasta tener datos reales.
- **Cierre:** compila con los datos del ensayo marcados como `entorno_prueba`.
- **Cierre actualizado (2026-11-28):** compila desde `develop` limpio con los datos reales de la Raspberry A,
  cada corrección del texto pasó por la auditoría de afirmaciones y el alumno revisó el PDF y confirmó el
  cierre.

### T-12 · Ensayo general y runbook
- `protocol/runbook-dia-pi.md`: pasos exactos desde grabar la microSD hasta respaldar resultados, con tiempos estimados y qué revisar en cada paso.
- Ensayo de punta a punta en la Raspberry A.
- **Cierre:** otra persona podría seguir el runbook sin preguntar.
- **Cierre actualizado (2026-11-28, D-57):** sin acceso a la Pi, el ensayo de punta a punta se sustituye
  por evidencia de ejecución por paso, verificación en la Mac y una lectura en frío
  (`context/etapas/etapa-6.md` §6.5).

### T-13 · Selección y ajuste del sistema operativo **[Pi]**

Agregada el 2026-11-19 a pedido del alumno. El playbook §14 solo pide «seleccionar una distribución
compatible y fijar versión en ambas tarjetas»; con 512 MB, lo que consume el SO en reposo es memoria que
no tiene el motor, así que la elección se **mide**, no se supone.

- **Criterios de descarte (sin medir):** debe ser de **64 bits** (MongoDB no existe para 32 bits en
  ARM), usar **glibc** (los binarios de MongoDB no corren con musl, por ejemplo en Alpine), tener
  PostgreSQL en sus repositorios, soportar oficialmente la Zero 2 W (firmware, Wi-Fi, `vcgencmd`) y tener
  soporte vigente.
- **Candidatos a evaluar:** Raspberry Pi OS Lite 64 bits (referencia), DietPi 64 bits (mínima,
  orientada a placas pequeñas), Ubuntu Server 26.04 LTS arm64 (más pesada; se evalúa como la alternativa
  oficial con otra pila, no por MongoDB: D-33). Se documentan como **descartadas sin medir**, con argumentos y fuentes:
  las versiones con escritorio gráfico (decisión del alumno, 2026-11-19), Alpine y las de 32 bits.
- **Medición por candidato** (misma microSD, misma fuente, recién arrancado, 10 min de reposo):
  memoria usada y disponible, swap, CPU en reposo, número de procesos y servicios activos, tiempo de
  arranque (`systemd-analyze`), espacio ocupado, temperatura en reposo, versión de PostgreSQL disponible,
  versión de glibc y kernel, hash de la imagen.
- **Ajuste del candidato elegido** (variante «mínima»): desactivar servicios innecesarios (Bluetooth,
  impresión, actualizaciones automáticas, etc.), memoria de GPU mínima, decisión sobre swap/zram. Cada
  ajuste se mide antes y después, y se aplica **igual** a las dos tarjetas y a ambos motores (no se
  ajusta el SO a favor de un motor).
- **Fuera de alcance salvo decisión del alumno:** compilar un kernel o una imagen a medida (`pi-gen`).
  Se puede intentar si los ajustes no bastan, pero cuesta tiempo y reproducibilidad.
- **Cierre:** tabla comparativa en `protocol/sistema-operativo.md`, ADR con la elección y los ajustes,
  imagen y versión fijadas, y el script de ajustes en `provision/`.
- **Cierre registrado (2026-11-28, D-58, D-59):** tabla, ADR-005 e imagen fijada; el único ajuste
  aplicado fue quitar el swap, así que no hay script de ajustes. Raspberry B quedó fuera (D-52).

### T-14 · Análisis de MongoDB y alternativas documentales **[Pi]**

Agregada el 2026-11-19. Resuelve las decisiones abiertas A-06 y A-07 (§3).

- **Investigación:** por qué los binarios oficiales de MongoDB ≥ 5.0 exigen ARMv8.2-A; qué opciones
  existen para el Cortex-A53 (ARMv8.0): 4.4.x oficial, builds comunitarias para Raspberry Pi, compilación
  propia; soporte, procedencia y diferencias funcionales con la versión del antecedente.
- **Prueba en hardware:** la oficial actual (documentar el error exacto) y luego cada opción viable, una a
  la vez, con desinstalación y verificación de limpieza entre ellas.
- **Alternativas documentales (si MongoDB no es viable o si aportan):** FerretDB y otros motores con API
  documental, evaluados por: corren en ARMv8.0 con 512 MB, ejecutan Q1/Q2 equivalentes y cuánto consumen.
  Advertencia a analizar: FerretDB usa PostgreSQL por debajo. Una alternativa **nunca sustituye en
  silencio** a MongoDB (playbook §7): MongoDB se reporta como no viable si es el caso, y la alternativa va
  como extensión con su propio valor de `engine` en el CSV y su desviación documentada.
- **Cierre:** `protocol/mongodb-opciones.md` con fuentes, evidencia en `results/raw/analisis/mongodb/`,
  ADR con la decisión del alumno y fila en `protocol/factibilidad.md`.

## 3. Orden de ejecución paso a paso (Raspberry disponible desde 2026-11-19)

Planeación completa aprobada por el alumno el 2026-11-19. **Ninguna decisión está cerrada de antemano:** el
sistema operativo, MongoDB y sus alternativas, PostgreSQL y los parámetros del benchmark se analizan con
evidencia en su etapa y los decide el alumno. Cada paso se hace uno a la vez, con explicación y revisión
(`CLAUDE.md` §Trabajo paso a paso).

Alcance definido por el alumno: si MongoDB oficial no corre, se analizan variantes de MongoDB **y también
otros motores documentales** (solo como extensión etiquetada, nunca como sustituto silencioso, playbook §7);
el SO con escritorio gráfico se descarta con argumentos, sin medirlo.

### Principios para todas las etapas

1. **Cada paso:** objetivo → qué aprendes → actividades → evidencia → cómo se verifica → revisión del alumno.
2. **Cada decisión abierta** sigue el mismo ciclo: opciones → criterios → medición o prueba → tabla
   comparativa → recomendación → **decisión del alumno** → ADR en `protocol/decisiones/` → bitácora.
3. Lo medido durante un análisis se guarda en `results/raw/analisis/<tema>/` (no es un resultado del
   benchmark, pero sí evidencia de la decisión).
4. Al cerrar cada etapa: 2 o 3 preguntas «Para defender» en la bitácora y la skill `registro-ia`.

### Decisiones abiertas (ninguna está cerrada)

> El estado vigente de cada decisión está en `context/decisiones.md` y `context/kg.json`; esta tabla
> solo fija en qué paso se analiza.

| ID | Decisión | Se analiza en |
|---|---|---|
| A-01 | ¿Se retira la Pi simulada y QEMU (T-05)? **Cerrada: sí (D-28, ADR-004)** | 0.2 |
| A-02 | Sistema operativo y versión | 1.1–1.4 |
| A-03 | Ajustes del SO (servicios, GPU, swap/zram) | 1.5–1.6 |
| A-04 | Conexión y alimentación Mac–Pi (Wi-Fi o Ethernet por USB; fuente dedicada o la Mac, D-29) y sincronización del reloj | 2.5 |
| A-05 | Cómo se mide la telemetría (frecuencia, herramientas, dónde se guarda) | 2.4 |
| A-06 | MongoDB: versión o build a usar, o declarar no viable | 3.1–3.3 |
| A-07 | Motor documental alternativo como extensión (si A-06 lo requiere) | 3.4 |
| A-08 | PostgreSQL: versión (distro o PGDG) y configuración de memoria | 3.5–3.6 |
| A-09 | Formación de los subconjuntos del dataset (1k–50k) | 4.1 |
| A-10 | ¿Q2 (Top-1000) sigue teniendo sentido con pocos documentos? | 4.3 |
| A-11 | Tamaños, tiempos, concurrencias y umbrales de parada | 5.3 (piloto) |
| A-12 | Diseño cruzado de disipadores / Raspberry B | 6.4 |

---

### Etapa 0 · Base del repositorio

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 0.0 | Commit y PR de los cambios pendientes de `feature/plan-accion-raspberry`, ya ampliados con este plan | PR fusionado en `develop` |
| 0.1 | **pre-commit:** qué es y qué revisa cada hook (gitleaks, ruff, shellcheck, básicos); instalar con `brew`; versiones fijas | Un secreto falso queda bloqueado |
| 0.2 | **ADR esenciales:** dataset `visitas` (D-01/D-02), un motor a la vez, cifras de ensayo no se reportan, y **A-01** (retirar el simulador: opciones y recomendación) | ADR revisados por el alumno |
| 0.3 | `protocol/supuestos.md` (S1–S10 con estado) y `protocol/desviaciones.md` vacía con su formato | Cada supuesto con forma de verificarse |

### Etapa 1 · Sistema operativo (T-13) — análisis y decisión

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 1.0 | **Material:** lector de microSD, fuente (voltaje/amperaje), cable, red de 2.4 GHz que permita comunicación entre equipos (no la de la universidad), Raspberry Pi Imager | Lista en `hardware/README.md` |
| 1.1 | **Investigación documental:** requisitos (64 bits, glibc, PostgreSQL en repos, soporte oficial de la Zero 2 W, `vcgencmd`, soporte vigente). Descartes argumentados: **escritorio gráfico** (consumo de RAM documentado por el fabricante y la comunidad), **Alpine** (musl), **32 bits** (sin MongoDB) | `protocol/sistema-operativo.md` §Descartes, con fuentes citadas |
| 1.2 | **Protocolo de medición en reposo** (igual para cada candidato): misma microSD, fuente, ubicación y conexión; arranque limpio; 10 min de reposo; script de lectura (`free`, `/proc/meminfo`, `vmstat`, `systemctl list-units --state=running`, `ps`, `systemd-analyze`, `df`, `vcgencmd`, versión de kernel, glibc y PostgreSQL disponible) | Script en `provision/medir_reposo.sh`, revisado antes de usarlo |
| 1.3 | **Medir candidatos**, uno por grabación: Raspberry Pi OS Lite 64, DietPi 64, Ubuntu Server 26.04 LTS arm64 (D-33), 3 arranques cada uno (D-32). Antes de regrabar, copiar todo a la Mac | `results/raw/analisis/so/<candidato>/` + hash de cada imagen |
| 1.4 | **Comparar y decidir A-02:** tabla (RAM disponible, servicios, CPU en reposo, arranque, disco, temperatura, versiones, soporte, facilidad para MongoDB). Recomendación y decisión del alumno | `sistema-operativo.md` §Comparación + ADR |
| 1.5 | **Análisis de ajustes (A-03):** lista de ajustes posibles (servicios, `gpu_mem`, Wi-Fi power save, swap en microSD / zram / ninguno, `journald` en RAM, actualizaciones automáticas). Para cada uno: qué hace, riesgo y si puede favorecer a un motor. Imagen a medida (`pi-gen`) solo si el alumno lo decide | Tabla de ajustes con recomendación |
| 1.6 | **Aplicar y medir ajustes** uno por uno (antes/después con el protocolo 1.2); quedarse solo con los que aportan; script `provision/ajustes_so.sh` | Tabla antes/después + ADR |

### Etapa 2 · Hardware y Fase 0 (playbook §8)

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 2.1 | **Inventario físico:** fotos (sin tickets), disipador, fuente, cable, número de modelo de la microSD, prueba de capacidad real y velocidad de la microSD | `hardware/README.md`, `hardware/fotos/` |
| 2.2 | **Acceso:** llaves SSH, hostname `edge-a`, `~/.ssh/config` en la Mac | `ssh edge-a` sin contraseña |
| 2.3 | **Script de inventario** (`hardware/inventario.sh`): SO, kernel, CPU, RAM, swap, microSD, `vcgencmd`, firmware, Wi-Fi | `hardware/edge-a.json` |
| 2.4 | **Análisis de telemetría (A-05):** qué leer (`/proc/stat`, `meminfo`, `diskstats`, RSS del motor, temperatura, frecuencia, `get_throttled`), a qué frecuencia, dónde escribir (`tmpfs`) y cómo traerlo. Opciones: script propio vs. herramientas (`vmstat`, `sar`); se mide el overhead de cada una | ADR + `telemetry/muestreador.sh` + overhead medido |
| 2.5 | **Análisis de red y reloj (A-04):** RTT y jitter por Wi-Fi vs. Ethernet por USB (gadget OTG); sincronización con chrony y desfase | Tabla RTT/jitter + ADR |
| 2.6 | **Línea base de 10 min** con el SO final y el muestreador (playbook §8 Fase 0); temperatura ambiente y flags de throttling | `results/raw/fase0/` |

### Etapa 3 · Factibilidad de los motores (Fase 1, T-04 y T-14) — análisis y decisión

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 3.1 | **Investigación de MongoDB:** por qué ≥ 5.0 exige ARMv8.2-A, qué versiones/builds existen para ARMv8.0 (4.4.x oficial, builds comunitarias para Raspberry, compilación propia), su soporte, procedencia y diferencias funcionales (p. ej., `allowDiskUse`, `$sort` de 100 MB en 4.4) | `protocol/mongodb-opciones.md` con fuentes |
| 3.2 | **Prueba en hardware:** instalar la oficial actual y documentar el error (*Illegal instruction*); probar las opciones viables de 3.1, una a la vez, con desinstalación y verificación de limpieza entre cada una | `results/raw/analisis/mongodb/` con logs |
| 3.3 | **Decidir A-06** con tabla (arranca, versión, procedencia, soporte, RAM basal, compatibilidad con Q1/Q2). Si ninguna es viable, MongoDB se reporta **no viable** | ADR + `protocol/factibilidad.md` |
| 3.4 | **Alternativas documentales (A-07, solo si aporta):** investigar FerretDB y otros motores con API documental; criterios: corre en ARMv8.0 y 512 MB, ejecuta Q1/Q2 equivalentes, overhead. Advertencia a evaluar: FerretDB usa PostgreSQL por debajo, así que compararía Postgres contra Postgres. Se etiqueta como extensión, con `engine` distinto en el CSV | Tabla + ADR; desviación documentada |
| 3.5 | **Investigación de PostgreSQL (A-08):** versión del SO vs. repositorio PGDG; parámetros de memoria con 512 MB (`shared_buffers`, `work_mem`, `max_connections`, paralelismo, JIT) y su riesgo de OOM, apoyado en lo aprendido en el antecedente | `protocol/postgresql-opciones.md` |
| 3.6 | **Ciclo de factibilidad de PostgreSQL:** instalar, configurar, prueba de humo, memoria basal y bajo consulta, desinstalar y verificar limpieza | ADR + `factibilidad.md` |
| 3.7 | **Ciclo completo del motor elegido de MongoDB** con la skill `factibilidad-motor` (caché de WiredTiger fijada, humo, memoria, limpieza) | `factibilidad.md` |

### Etapa 4 · Dataset y consultas

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 4.1 | **Análisis de subconjuntos (A-09):** generar cada tamaño por separado vs. muestrear uno grande; efecto en fechas, pacientes y selectividad de Q1/Q2 | ADR |
| 4.2 | **Generador** del esquema `visitas`, semilla fija, manifiesto y hash por tamaño | Mismo hash en dos ejecuciones |
| 4.3 | **Análisis de Q2 (A-10):** candidatos por tamaño (con 1k no hay 1,000), qué tanto estresa memoria; opciones: K proporcional, periodo más amplio o reportar tal cual | ADR / desviación |
| 4.4 | **Q1 y Q2** en MongoDB (sintaxis compatible con la versión elegida) y SQL; índices | Archivos en `workloads/` |
| 4.5 | **Verificación de equivalencia** en la Pi, motor por motor, con el tamaño más pequeño y uno grande | Mismo resultado y hash en ambos |

### Etapa 5 · Runner y piloto

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 5.1 | **Runner mínimo:** 1 cliente, 1 corrida, latencias y percentiles, CSV de 35 columnas exactas | Una fila válida |
| 5.2 | Concurrencia (1 → 2 → 5), criterios de parada (temperatura, OOM, reinicio, conexión, bajo voltaje), checkpoints y estados `completed/interrupted/failed` | Interrupción provocada que se retoma |
| 5.3 | **Piloto** (3 repeticiones) y **análisis A-11:** hasta qué tamaño es estable, duración de warm-up/medición/cooldown, concurrencias viables | ADR del piloto |

### Etapa 6 · Matriz, análisis y reporte

| Paso | Contenido | Evidencia / verificación |
|---|---|---|
| 6.1 | Matriz final (≥ 5 repeticiones válidas por celda) | `results/raw/` y CSV completo |
| 6.2 | Consolidación (mediana, IQR, n, fallidas) y figuras | Generado por scripts |
| 6.3 | Reporte LaTeX en 3 niveles (exploratorio, descriptivo, diagnóstico), auditado con `auditor-reporte` | `report/main.pdf`, `ia/auditorias/` |
| 6.4 | **A-12:** Raspberry B o intercambio de disipadores; si no hay, la limitación se declara | ADR + sección del reporte |

## 4. Riesgos de implementación

| Riesgo | Mitigación |
|---|---|
| Sin simulador (ADR-004), el desarrollo del runner y la telemetría ocupa la Raspberry | Pruebas de desarrollo cortas; lo medido fuera del protocolo de una corrida no es un resultado (ADR-003) |
| MongoDB solo viable en 4.4 | Consultas compatibles con 4.4 desde el diseño; diferencias documentadas |
| Wi-Fi inestable | RTT por corrida; evaluar Ethernet sobre USB (gadget OTG) en el runbook |
| Tiempo de la matriz | Configuración por celda; las dos tarjetas en paralelo si hay B |
| Texto genérico de IA | Agente auditor que contrasta cada afirmación del reporte con CSV/telemetría |
