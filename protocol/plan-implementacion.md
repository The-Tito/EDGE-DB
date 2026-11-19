# Plan de implementación · EDGE-DB

> Fecha: 2026-11-16. Autor del plan: Claude Opus 5.5 (revisado por el alumno). Ejecución: el alumno,
> **paso a paso y con auditoría de cada avance**, con apoyo del asistente (ver `CLAUDE.md` §Trabajo paso
> a paso). Insumos: `protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf` y
> `protocol/analisis-inicial.md` (supuestos S1–S10 y riesgos). Antecedente: `Anterior experimento/`.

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
├── simulator/                Pi simulada (Docker) y pruebas QEMU de MongoDB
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
- `protocol/equivalencias-orders.md`: campo a campo y consulta a consulta.
- `protocol/bitacora.md`: fecha — paso · resultado · decisión · evidencia.
- **Cierre:** cada supuesto tiene dueño y forma de verificarse.

### T-03 · Inventario de hardware **[Pi]**
- `hardware/inventario.sh`: SO, kernel, arquitectura, `lscpu`, `/proc/cpuinfo` (modelo de placa), RAM, swap/zram, `gpu_mem`, microSD (`/sys/block/mmcblk0/device/{name,manfid,oemid,serial}`, tamaño), `vcgencmd` (temp, clock, volts, `get_throttled`), versión de firmware, IP/RSSI de Wi-Fi. Salida JSON + texto.
- Prueba rápida de microSD (lectura/escritura secuencial y aleatoria pequeña) con parámetros fijos.
- **Cierre:** corre en la Pi simulada (con campos `vcgencmd` vacíos sin fallar).

### T-04 · Aprovisionamiento **[Pi]**
- `provision/bootstrap.sh`: hostname por dispositivo (`edge-a`, `edge-b`), llave SSH, `gpu_mem=16`, swap según decisión (por defecto: desactivar swap en microSD y documentar), chrony/NTP, deshabilitar servicios innecesarios, `tmpfs` para telemetría.
- `provision/{mongo,postgres}/instalar.sh`, `desinstalar.sh`, `verificar_limpieza.sh` (sin procesos, servicios, puertos ni paquetes del motor), `configurar.sh` (archivos de configuración versionados: caché de WiredTiger, `shared_buffers`, `work_mem`, paralelismo, escucha en la red).
- Prueba de humo por motor (Fase 1 del playbook): iniciar, insertar, consultar, reiniciar, verificar persistencia, apagar.
- **Cierre:** ciclo completo instalar → humo → desinstalar → limpieza → otro motor, en la Pi simulada, con log exportado a la Mac.

### T-05 · Pi simulada y factibilidad previa de MongoDB
- `simulator/`: contenedor Debian ARM64 (misma base que Raspberry Pi OS fijada), `--memory 512m`, sshd, sin swap. Permite probar provisión, runner y telemetría por SSH igual que en la Pi.
- `simulator/qemu/`: ejecutar `mongod --version` y una prueba de arranque con `qemu-aarch64 -cpu cortex-a53` para: MongoDB 4.4.x oficial, 7.0/8.0 oficial y al menos un build comunitario para Raspberry Pi. Registrar cuál da *Illegal instruction*.
- **Cierre:** tabla de factibilidad previa en `protocol/` marcada como «emulación, a confirmar en hardware».

### T-06 · Dataset
- `dataset/generador.py`: esquema lógico de `visitas` (D-01), semilla fija, tamaños parametrizables (candidatos 1k, 5k, 10k, 25k, 50k). Decidir y documentar cómo se forman los subconjuntos (recomendado: misma distribución, pacientes proporcionales al tamaño, periodo y fecha final fijos).
- Manifiesto por tamaño: documentos, total de medicamentos, bytes JSON, distribución de tamaños, filas que pasan el filtro de Q1, candidatos de Q2, semilla, sha256.
- `dataset/cargar.py`: carga el mismo archivo en el motor activo; registra tamaño almacenado por motor y tiempo de carga.
- **Cierre:** generar dos veces da el mismo sha256; carga verificada en ambos motores en la Pi simulada.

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
- **Cierre:** en la Pi simulada produce series válidas; los campos exclusivos de la Pi quedan vacíos, no en cero.

### T-09 · Runner
- `runner/` en la Mac: para cada corrida → verificación previa (dispositivo, dataset y hash, temperatura bajo umbral, flags de throttling, memoria libre, RTT, reloj) → iniciar muestreador → warm-up → medición → cooldown → recoger telemetría → validar resultado → escribir fila → respaldar.
- Carga en lazo cerrado, N clientes en procesos separados, una conexión cada uno; percentiles por rango más cercano; latencia medida en el cliente.
- **Todos los tiempos, tamaños, concurrencias y umbrales en un archivo de configuración** (`runner/config.yaml`); los valores de nube no se trasladan.
- Criterios de parada (playbook §11): reinicio, OOM, corrupción, pérdida de conexión, alimentación inestable (bit de bajo voltaje), temperatura no segura. La corrida queda `interrupted` o `failed` con causa.
- Checkpoints: estado de la matriz en disco; relanzar continúa donde se quedó; una repetición no duplica filas.
- CSV con las **35 columnas exactas** del playbook §12.2 (sin agregar ni renombrar); detalles extra en `results/raw/<run_id>/meta.json`.
- **Cierre:** matriz reducida completa en la Pi simulada, con una interrupción provocada (matar SSH) y recuperación.

### T-10 · Análisis
- `runner/consolidar.py` (o `analysis/`): por celda → mediana, IQR, n válidas, corridas fallidas; sin eliminar extremos sin causa documentada.
- Figuras: P95/P99 vs tamaño, throughput vs concurrencia, RSS y memoria disponible, temperatura/frecuencia en el tiempo, I/O, energía (si hay).
- **Cierre:** genera todo desde `results/` del ensayo, sin intervención manual.

### T-11 · Reporte
- `report/main.tex` con: método, hardware, factibilidad, y los **tres niveles** de análisis — exploratorio (qué hay, qué falló, distribuciones), descriptivo (mediana/IQR/n por celda) y diagnóstico (qué recurso explica cada degradación, con evidencia de telemetría y planes). Límites operativos y recomendaciones. Sección de uso de IA.
- `report/generar.py` escribe tablas y copia figuras; compila con Tectonic.
- Texto de resultados **vacío o con marcadores** hasta tener datos reales.
- **Cierre:** compila con los datos del ensayo marcados como `entorno_prueba`.

### T-12 · Ensayo general y runbook
- `protocol/runbook-dia-pi.md`: pasos exactos desde grabar la microSD hasta respaldar resultados, con tiempos estimados y qué revisar en cada paso.
- Ensayo de punta a punta en la Pi simulada.
- **Cierre:** otra persona podría seguir el runbook sin preguntar.

## 3. Lo que queda para el hardware

1. Grabar Raspberry Pi OS Lite 64 bits (versión fija) y correr `bootstrap` + inventario.
2. Fase 0: 10 min de reposo; overhead del muestreador.
3. Fase 1: factibilidad real de cada motor (confirma o refuta T-05).
4. Piloto (3 repeticiones): fijar tamaños, tiempos de warm-up/medición/cooldown, concurrencias viables.
5. Matriz final (≥ 5 repeticiones válidas por celda), consolidación y análisis diagnóstico con datos reales.
6. Si se consigue la Raspberry B o se pueden cambiar los disipadores: diseño cruzado.

## 4. Riesgos de implementación

| Riesgo | Mitigación |
|---|---|
| La Pi simulada no reproduce systemd, `vcgencmd` ni la microSD | Los scripts detectan el entorno y degradan sin fallar; nada medido ahí se reporta |
| MongoDB solo viable en 4.4 | Consultas compatibles con 4.4 desde el diseño; diferencias documentadas |
| Wi-Fi inestable | RTT por corrida; evaluar Ethernet sobre USB (gadget OTG) en el runbook |
| Tiempo de la matriz | Configuración por celda; las dos tarjetas en paralelo si hay B |
| Texto genérico de IA | Agente auditor que contrasta cada afirmación del reporte con CSV/telemetría |
