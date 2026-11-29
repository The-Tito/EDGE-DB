# Análisis inicial · EDGE-DB en Raspberry Pi Zero 2 W

> Documento de **análisis, no de construcción**: todavía no se ha instalado ni ejecutado nada.
> **Fecha:** 15 de noviembre de 2026.
> **Fuentes:** `protocol/EDGE_DB_Playbook_Raspberry_Pi_Zero_2W.pdf` (especificación), instrucciones de
> entrega del profesor y el experimento anterior (`Anterior experimento/Experimento/experimento`).

---

## 1. Qué se pide

Caracterizar **rendimiento, estabilidad y huella de recursos** de MongoDB y PostgreSQL JSONB al ejecutar
Q1 y Q2 en una Raspberry Pi Zero 2 W (512 MB de RAM), **un motor a la vez**, y ver si la disipación
térmica cambia algo. No es «¿quién gana?», sino **¿hasta dónde llega cada motor, qué recurso lo frena y
a qué costo?**

| Pregunta | Qué responde | Fuente del dato |
|---|---|---|
| M1 | Hasta qué tamaño y carga es estable cada motor | Estado de cada corrida (`completed/interrupted/failed`, OOM, reinicio) |
| M2 | Cómo crecen P95/P99 y cae el throughput con volumen y concurrencia | Latencias medidas en el cliente externo |
| M3 | Qué recurso explica la degradación (CPU, RAM, microSD) | Muestreo en la tarjeta: `/proc`, I/O, memoria disponible |
| M4 | Si el disipador cambia temperatura, frecuencia, throttling y rendimiento | `vcgencmd measure_temp`, `measure_clock arm`, `get_throttled` |
| M5 | Energía por corrida y por 1,000 documentos | Solo si hay medidor USB; si no, se excluye (no se estima) |

**Criterio de éxito del playbook:** protocolo reproducible, motores en secuencia, resultados fuera de la
tarjeta, recuperación ante interrupciones, factibilidad documentada, resultados validados y límites
operativos explícitos. **No exige que ambos motores completen todos los tamaños**: un motor que no se
instala o cae por OOM es un resultado válido si se documenta.

## 2. Qué se entrega y cómo se evalúa

| Requisito | Implicación práctica |
|---|---|
| Repositorio con todo el proceso: agentes, rules, skills, tools, prompts y CSV | A diferencia del experimento anterior, **`docs/` y `context/` no pueden quedar fuera de git**. Hay que versionar `.claude/` (skills, agents, rules), el registro de prompts y el CSV |
| Coincidencias entre repositorios invalidan la entrega | El código debe ser propio y justificado por decisiones propias. Reutilizar nuestro propio experimento anterior es defendible si se declara como antecedente, pero **no copiarlo tal cual**: el contexto cambia (sin Docker, sin cgroups, otro CSV) |
| Reporte en 3 niveles: exploratorio, descriptivo y diagnóstico, LaTeX + PDF en `report/` | Exploratorio = qué hay en los datos y qué falló; descriptivo = mediana, IQR, n válidas por celda; diagnóstico = **por qué** (qué recurso explica cada caída, con evidencia). Nada de conclusiones genéricas |
| Documentar modelos de IA usados | Registro de modelo, fecha, prompt y resultado; todo texto generado se audita antes de entrar al reporte |
| Primeras 4 entregas completas quedan exentas | La velocidad importa, pero una entrega incompleta no cuenta |

## 3. Qué cambia respecto al experimento anterior

| Aspecto | Antes (Docker en Mac M4 Pro) | Ahora (Pi Zero 2 W) |
|---|---|---|
| Limitación de recursos | Artificial: cgroups v2 (perfiles A/B/C) | Física: 4× Cortex-A53 a 1 GHz, 512 MB compartidos con el SO, microSD |
| Throttling | CFS de cgroups (`throttled_usec`) | **Térmico y por bajo voltaje** (`vcgencmd get_throttled`) |
| Factor experimental | Perfil de recursos | Dispositivo/condición térmica (con y sin disipador) |
| Dataset | 500k fijo | Escalonado: 1k, 5k, 10k, 25k, 50k (candidatos; el piloto decide) |
| Concurrencia | 1, 10, 50 | 1 → 2 → 5, solo si hay estabilidad |
| Repeticiones | 3 | 3 en piloto, **≥ 5 válidas** por celda final |
| Telemetría | cAdvisor + Node Exporter + Prometheus | No caben en 512 MB: muestreador ligero en la tarjeta y **medir su overhead** |
| Motores | Contenedores, ambos disponibles | **Instalar → medir → desinstalar → verificar limpieza → instalar el otro** |
| CSV | 14 columnas | 35 columnas (§12.2 del playbook) con `status` `completed/interrupted/failed` |
| Red | Localhost | Wi-Fi 2.4 GHz (la Zero 2 W no tiene Ethernet): RTT y jitter entran en la latencia |

Lo **reutilizable como conocimiento** (no como archivos copiados): lazo cerrado, clientes en procesos
separados, percentiles por rango más cercano, verificación de equivalencia de resultados entre motores,
`EXPLAIN`, ejecución por rondas retomable, y las trampas ya encontradas (ver §5.6).

## 4. Supuestos del playbook que hay que confirmar y documentar

| # | Supuesto | Estado / qué hacer |
|---|---|---|
| S1 | MongoDB corre en ARM64 de la Pi Zero 2 W | **Riesgo alto** (ver §5.1). Se prueba en la fase de factibilidad |
| S2 | 512 MB alcanzan para SO + motor + carga | Medir memoria basal con el SO mínimo; `gpu_mem` mínimo |
| S3 | Ambas tarjetas son equivalentes salvo el disipador | Falso por diseño: el efecto está confundido con la identidad de la tarjeta. Mitigar con diseño cruzado |
| S4 | Los disipadores se pueden intercambiar | Confirmar físicamente (los adhesivos suelen no reutilizarse bien) |
| S5 | Hay medidor USB de energía | Confirmar modelo, precisión y frecuencia de muestreo; si no, M5 se excluye |
| S6 | Mismo SO, microSD y fuente en ambas | Comprar 2 microSD idénticas; misma imagen y versión; mismo modelo de fuente y cable. **microSD de la tarjeta A (comprada el 2026-11-08):** ADATA microSDHC 32 GB, UHS-I, Class 10, V10, A1 (empaque: hasta 100 MB/s de lectura; 1,500/500 IOPS aleatorios de lectura/escritura). Falta anotar el número de modelo impreso al reverso del empaque y conseguir la misma para la tarjeta B |
| S7 | El esquema del antecedente es `orders` (`order_id`, `customer`, `items`…) | **Por decidir:** nuestro antecedente fue Bariatría (`visitas`). Ver §6 |
| S8 | Los tamaños 1k–50k son adecuados | El piloto fija el límite real |
| S9 | Tiempos de warm-up/medición/cooldown | No trasladar 60/300/60 s: definirlos con el piloto |
| S10 | Q2 estresa memoria e I/O | Ya sabemos que Top-1000 se resuelve con top-N heapsort / `$sort`+`$limit` (~1,000 filas). Con 1k documentos ni siquiera hay 1,000 candidatos. Hay que declararlo y medir cuántas filas entran al ordenamiento |

## 5. Riesgos técnicos identificados

### 5.1 MongoDB en la Pi Zero 2 W (el más importante)

- Los binarios oficiales de **MongoDB 5.0 en adelante requieren ARMv8.2-A**. El Cortex-A53 de la Zero 2 W
  es ARMv8.0, por lo que se espera un fallo de instrucciones si el ejecutable llega a una incompatible.
  El mínimo de ARMv8.2-A se aplicó también a 4.4 a partir de **4.4.19**.
- Las opciones son 4.4.18 oficial, una compilación comunitaria o una compilación propia. En 4.4,
  el ordenamiento bloqueante de agregación tiene un límite predeterminado de 100 MiB y el uso de disco
  requiere `allowDiskUse: true`. Las versiones y sus dependencias se contrastan en el [paso 3.1](../protocol/mongodb-opciones.md).
- **Esto es exactamente lo que el playbook pide verificar** («verificar compatibilidad ARM64»;
  «no se sustituirá silenciosamente»). La decisión y su evidencia van al registro de factibilidad.
- La configuración explícita de la caché de WiredTiger depende de la versión elegida. El código
  upstream de 7.0.40 acepta valores desde `0.25` en `wiredTigerCacheSizeGB`. El máximo de caché
  interna y la memoria total del proceso se registran como datos distintos. [Paso 3.1](../protocol/mongodb-opciones.md#qué-condiciona-la-factibilidad)

### 5.2 PostgreSQL

- Instala sin problema desde el repositorio de la distribución (versión fija por la distro; no será la
  18.4 del antecedente). Configuración de fábrica pensada para más RAM: `shared_buffers` 128 MB es ~25 %
  de la tarjeta.
- Hallazgo heredado: el planificador estima 100 elementos por `jsonb_array_elements` (hay ~3) y Q1 terminó
  ordenando filas completas y volcando a disco. En la Pi el volcado va a la **microSD**.
- `work_mem` es por nodo y por proceso, y Postgres lanza trabajadores paralelos: con 4 núcleos y
  concurrencia 5 la memoria se multiplica. En el antecedente esto produjo OOM.

### 5.3 Memoria, swap y OOM

- Raspberry Pi OS trae swap (archivo en la microSD o zram, según la versión). Swap en microSD falsea la
  latencia y desgasta la tarjeta; zram consume CPU. **Decidir y fijar igual en ambas tarjetas**, y
  registrar `oom_killed` desde `dmesg`/journal.
- Un OOM o un congelamiento por *thrashing* puede dejar la tarjeta sin responder por SSH: el runner
  necesita tiempo límite y reconexión, y la corrida queda `interrupted`/`failed` con checkpoint.

### 5.4 microSD

- I/O aleatorio lento y muy variable entre marcas: es un factor de confusión si las tarjetas no son
  idénticas. Registrar marca, modelo y una prueba rápida de lectura/escritura.
- Corte de energía durante escritura = posible corrupción. Respaldo de resultados fuera de la tarjeta
  después de cada corrida.

### 5.5 Red, reloj y medición externa

- Sin Ethernet: Wi-Fi 2.4 GHz con jitter de varios ms. En consultas cortas (Q2 con pocos documentos) el
  RTT puede pesar más que la consulta. Medir RTT antes de cada corrida y, si es posible, guardar también el
  tiempo del lado del servidor. Alternativa a evaluar: **Ethernet sobre USB (modo gadget OTG)**, más estable.
- La Pi no tiene reloj de tiempo real: sincronizar con NTP/chrony y registrar el desfase.
- El muestreador en la tarjeta (CPU, RAM, I/O, temperatura, frecuencia, throttling) debe ser mínimo
  (shell o Python sin dependencias) y su overhead medido en reposo.

### 5.6 Térmico y alimentación

- La Zero 2 W reduce frecuencia al acercarse a ~80 °C (soft limit configurable). Sin disipador, a 4 núcleos
  sostenidos puede ocurrir. El playbook prohíbe inducir sobretemperatura deliberadamente: definir un
  umbral de parada.
- **Bajo voltaje** (fuente o cable débil) también activa throttling y se confunde con el efecto térmico.
  `get_throttled` distingue ambos bits: registrarlo antes y después de cada corrida.
- Temperatura ambiente: registrarla; si cambia entre sesiones, sesga M4.

### 5.7 Tiempo de ejecución

Matriz máxima: 2 tarjetas × 2 motores × 5 tamaños × 2 consultas × 3 concurrencias × 5 repeticiones =
**600 corridas** (1,200 con el cruce de disipadores). Con el ciclo de ~7 min del antecedente serían
70 h solo para la primera mitad. Habrá que recortar: ventanas más cortas definidas por el piloto,
concurrencia solo donde haya estabilidad, y correr ambas tarjetas en paralelo (son independientes).

### 5.8 Integridad académica e IA

- Varios equipos partirán del mismo playbook y del mismo dataset de ejemplo: el riesgo de «coincidencia
  conceptual» es real. Diferenciadores legítimos: decisiones propias documentadas, bitácora, evidencia
  cruda y análisis diagnóstico basado en nuestros datos.
- Todo texto asistido por IA se revisa contra los datos antes de entrar al reporte.

## 6. Decisiones abiertas (antes de construir)

1. **Dataset:** ¿`orders` del playbook o `visitas` de Bariatría? El playbook dice «conservar el esquema
   lógico del experimento antecedente» y nombra los campos de `orders`; nuestro antecedente aprobado fue
   Bariatría.
2. **MongoDB:** ¿qué versión/build se intentará primero y cuál es el criterio para declararlo no viable?
3. **Hardware disponible hoy:** microSD (marca/modelo), fuentes, cables, medidor USB, disipadores
   intercambiables o no.
4. **SO:** Raspberry Pi OS Lite 64 bits (versión fija) es la opción natural para MongoDB; swap/zram a decidir.
5. **Conexión:** Wi-Fi o Ethernet sobre USB.
6. **Modalidad:** individual o en equipo; fecha límite.

## 6.1 Estado al 2026-11-16

- Dataset: pregunta enviada al profesor (`orders` o `visitas`). **Respuesta (2026-11-16, 6:51):**
  «Lógico. Digamos así. Tenemos unos [datos] los metemos en la bd luego consultamos». Interpretación:
  lo que se conserva es el **esquema lógico** (estructura del documento y patrón de consultas), no un
  archivo de datos concreto; los datos se generan de nuevo. No responde explícitamente `orders` frente a
  `visitas`. Guardar la captura como evidencia en `protocol/`.
- Raspberry: aún no se tiene. Será la **A (con disipador)**. microSD ya comprada (ver S6).
- Plan: avanzar con Docker todo lo que no depende del hardware, y dejar el flujo listo para la Pi.

## 7. Siguiente paso sugerido

Fase 0 en una sola tarjeta: flashear el SO, inventario de hardware, 10 min de reposo con el muestreador,
y una prueba de humo de instalación de MongoDB (¿arranca o *Illegal instruction*?). Ese resultado define
buena parte del resto del diseño.
