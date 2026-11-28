# Resultados por condición

96 intentos físicos. Completados: 71. Fallidos: 14. Interrumpidos: 11.

Los corchetes muestran los cuartiles inclusivos Q1–Q3 alrededor de la mediana entre corridas válidas. Con una sola corrida se muestra el valor individual. Cada fila agrupa controles, sondeos y confirmaciones del mismo montaje y condición. RAM es el mínimo disponible por corrida, CPU es el uso medio, escritura es el total de la microSD durante la ventana y temperatura es el máximo del SoC.

El contador final de OOM estuvo disponible en 94 intentos. El mayor valor registrado fue 0.

## MongoDB · Q1

Mayor volumen con recibo de carga y verificación del motor: 400,000 visitas.

| Bloque | Visitas | Clientes | Válidas/intentos | Consultas/s | P95 (ms) | CPU (%) | RAM (MB) | Escritura (MB) | Temp. (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ampliado | 50000 | 1 | 0/1 | — | — | — | — | — | — |
| concurrencia | 50000 | 1 | 2/2 | 0.41 [0.41–0.41] | 2458.18 [2455.75–2460.61] | 26.08 [26.08–26.09] | 257.20 [245.66–268.73] | 10.41 [6.92–13.90] | 45.62 [44.81–46.43] |
| concurrencia | 50000 | 5 | 5/5 | 1.55 [1.55–1.55] | 3488.69 [3486.84–3500.49] | 99.80 [99.78–99.82] | 232.89 [231.47–241.92] | 4.33 [4.28–4.36] | 58.00 [56.92–58.53] |
| concurrencia | 50000 | 6 | 0/2 | — | — | — | — | — | — |
| inicial | 50000 | 1 | 1/1 | 0.41 | 2456.31 | 26.05 | 277.15 | 3.66 | 42.39 |
| inicial | 100000 | 1 | 1/1 | 0.20 | 4908.12 | 26.09 | 224.39 | 4.85 | 44.01 |
| reanudado | 50000 | 1 | 2/2 | 0.41 [0.41–0.41] | 2464.39 [2461.46–2467.31] | 26.02 [26.01–26.02] | 170.05 [115.03–225.06] | 10.27 [7.17–13.37] | 45.62 [45.35–45.89] |
| reanudado | 100000 | 1 | 5/6 | 0.20 [0.20–0.20] | 4917.13 [4903.47–4922.63] | 26.06 [26.05–26.06] | 57.14 [56.76–58.68] | 3.83 [3.72–3.85] | 46.70 [46.16–46.70] |
| reanudado | 125000 | 1 | 0/2 | — | — | — | — | — | — |
| reanudado | 150000 | 1 | 0/2 | — | — | — | — | — | — |
| reanudado | 200000 | 1 | 0/2 | — | — | — | — | — | — |

## PostgreSQL · Q1

Mayor volumen con recibo de carga y verificación del motor: 200,000 visitas.

| Bloque | Visitas | Clientes | Válidas/intentos | Consultas/s | P95 (ms) | CPU (%) | RAM (MB) | Escritura (MB) | Temp. (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| concurrencia | 50000 | 1 | 2/2 | 0.50 [0.50–0.50] | 2017.71 [2009.59–2025.83] | 25.86 [25.81–25.91] | 297.14 [291.21–303.08] | 37.54 [23.92–51.16] | 46.43 [46.29–46.56] |
| concurrencia | 50000 | 5 | 5/5 | 1.83 [1.81–1.83] | 3425.61 [3401.26–3434.93] | 96.49 [95.48–96.50] | 270.43 [264.65–273.29] | 4178.13 [4090.72–4178.60] | 56.92 [56.38–57.46] |
| inicial | 50000 | 1 | 2/2 | 0.49 [0.49–0.50] | 2055.25 [2053.71–2056.79] | 25.84 [25.83–25.86] | 301.29 [295.38–307.19] | 93.26 [73.37–113.15] | 46.16 [45.89–46.43] |
| inicial | 50000 | 5 | 1/1 | 1.81 | 3363.83 | 95.71 | 273.50 | 4130.06 | 58.00 |
| inicial | 100000 | 1 | 1/3 | 0.23 | 4386.99 | 25.92 | 284.98 | 139.37 | 46.16 |
| inicial | 125000 | 1 | 0/2 | — | — | — | — | — | — |
| inicial | 150000 | 1 | 0/2 | — | — | — | — | — | — |
| inicial | 200000 | 1 | 0/2 | — | — | — | — | — | — |

## MongoDB · Q2

Mayor volumen con recibo de carga y verificación del motor: 400,000 visitas.

| Bloque | Visitas | Clientes | Válidas/intentos | Consultas/s | P95 (ms) | CPU (%) | RAM (MB) | Escritura (MB) | Temp. (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| concurrencia | 50000 | 1 | 2/2 | 4.00 [3.98–4.02] | 252.48 [251.23–253.73] | 25.76 [25.75–25.77] | 241.81 [238.67–244.95] | 0.62 [0.57–0.68] | 45.62 [44.81–46.43] |
| concurrencia | 50000 | 5 | 5/5 | 14.69 [14.67–14.74] | 424.04 [418.76–424.54] | 99.39 [99.35–99.40] | 251.88 [247.17–254.45] | 0.80 [0.77–0.85] | 51.54 [51.00–51.54] |
| concurrencia | 50000 | 6 | 5/5 | 14.53 [14.53–14.56] | 547.79 [547.33–548.02] | 99.55 [99.54–99.56] | 260.37 [258.71–260.51] | 0.95 [0.88–1.05] | 51.54 [51.00–51.54] |
| concurrencia | 50000 | 8 | 1/1 | 14.39 | 640.84 | 99.95 | 254.32 | 0.90 | 50.46 |
| concurrencia | 50000 | 12 | 1/1 | 14.01 | 984.53 | 99.97 | 254.00 | 0.95 | 51.54 |
| concurrencia | 50000 | 16 | 5/5 | 13.77 [13.77–13.77] | 1329.60 [1326.68–1333.97] | 99.98 [99.97–99.98] | 256.08 [246.29–256.35] | 0.91 [0.75–0.92] | 51.54 [51.54–51.54] |
| inicial | 50000 | 1 | 1/1 | 4.07 | 248.43 | 25.63 | 285.71 | 0.52 | 42.93 |
| inicial | 100000 | 1 | 1/1 | 2.19 | 459.12 | 26.14 | 227.27 | 0.37 | 44.55 |
| reanudado | 50000 | 1 | 2/2 | 4.05 [4.04–4.05] | 249.59 [249.47–249.70] | 25.67 [25.63–25.70] | 59.40 [58.17–60.64] | 0.62 [0.59–0.66] | 44.28 [44.14–44.41] |
| reanudado | 100000 | 1 | 1/1 | 2.19 | 460.04 | 25.84 | 62.76 | 0.56 | 44.01 |
| reanudado | 200000 | 1 | 1/1 | 1.13 | 890.28 | 26.02 | 59.66 | 0.53 | 44.55 |
| reanudado | 400000 | 1 | 5/5 | 0.33 [0.32–0.33] | 3902.46 [3802.19–4537.95] | 21.59 [21.45–21.68] | 46.59 [44.86–48.32] | 0.54 [0.53–0.68] | 44.01 [43.47–44.01] |

## PostgreSQL · Q2

Mayor volumen con recibo de carga y verificación del motor: 200,000 visitas.

| Bloque | Visitas | Clientes | Válidas/intentos | Consultas/s | P95 (ms) | CPU (%) | RAM (MB) | Escritura (MB) | Temp. (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| concurrencia | 50000 | 1 | 2/2 | 10.85 [10.84–10.86] | 93.37 [93.24–93.49] | 25.45 [25.42–25.49] | 324.54 [324.06–325.01] | 0.00 [0.00–0.00] | 45.08 [44.55–45.62] |
| concurrencia | 50000 | 5 | 5/5 | 39.17 [38.93–39.20] | 182.09 [181.22–184.92] | 99.24 [98.73–99.37] | 311.73 [309.22–311.83] | 0.00 [0.00–0.00] | 48.31 [47.24–49.93] |
| inicial | 50000 | 1 | 2/2 | 10.85 [10.84–10.86] | 93.30 [93.21–93.40] | 25.41 [25.35–25.46] | 326.20 [325.91–326.48] | 1.22 [0.61–1.84] | 45.62 [45.35–45.89] |
| inicial | 50000 | 5 | 0/1 | — | — | — | — | — | — |
| inicial | 100000 | 1 | 5/5 | 2.77 [2.76–2.77] | 362.99 [362.91–363.53] | 26.09 [26.05–26.10] | 324.87 [324.73–325.41] | 0.00 [0.00–0.04] | 46.16 [46.16–46.16] |
| inicial | 125000 | 1 | 0/2 | — | — | — | — | — | — |
| inicial | 150000 | 1 | 0/2 | — | — | — | — | — | — |
| inicial | 200000 | 1 | 0/2 | — | — | — | — | — | — |

## Estados y soporte de P99 por condición

Respuestas indica el mínimo y máximo de consultas completas por corrida válida. Las causas corresponden a los metadatos originales.

| Motor | Consulta | Bloque | Visitas | Clientes | Fallidas | Interrumpidas | Respuestas | P99 (ms) | Causas |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| MongoDB | Q1 | ampliado | 50000 | 1 | 0 | 1 | — | — | 1 × La Pi no volvió a la banda térmica inicial dentro del plazo. |
| MongoDB | Q1 | concurrencia | 50000 | 1 | 0 | 0 | 123–123 | 2460.59 [2458.27–2462.91] | — |
| MongoDB | Q1 | concurrencia | 50000 | 5 | 0 | 0 | 468–470 | 3618.29 [3618.09–3630.84] | — |
| MongoDB | Q1 | concurrencia | 50000 | 6 | 0 | 2 | — | — | 2 × Se perdió la conexión de un cliente (NetworkTimeout). |
| MongoDB | Q1 | inicial | 50000 | 1 | 0 | 0 | 123–123 | 2459.23 | — |
| MongoDB | Q1 | inicial | 100000 | 1 | 0 | 0 | 62–62 | 4911.31 | — |
| MongoDB | Q1 | reanudado | 50000 | 1 | 0 | 0 | 122–123 | 2466.58 [2463.82–2469.34] | — |
| MongoDB | Q1 | reanudado | 100000 | 1 | 0 | 1 | 61–62 | 4923.99 [4913.41–4927.24] | 1 × Se perdió la conexión de un cliente (NetworkTimeout). |
| MongoDB | Q1 | reanudado | 125000 | 1 | 0 | 2 | — | — | 2 × Se perdió la conexión de un cliente (NetworkTimeout). |
| MongoDB | Q1 | reanudado | 150000 | 1 | 0 | 2 | — | — | 2 × Se perdió la conexión de un cliente (NetworkTimeout). |
| MongoDB | Q1 | reanudado | 200000 | 1 | 0 | 2 | — | — | 2 × Se perdió la conexión de un cliente (NetworkTimeout). |
| MongoDB | Q2 | concurrencia | 50000 | 1 | 0 | 0 | 119–122 | 254.85 [253.90–255.80] | — |
| MongoDB | Q2 | concurrencia | 50000 | 5 | 0 | 0 | 443–445 | 487.20 [474.55–499.25] | — |
| MongoDB | Q2 | concurrencia | 50000 | 6 | 0 | 0 | 440–442 | 560.61 [560.17–561.21] | — |
| MongoDB | Q2 | concurrencia | 50000 | 8 | 0 | 0 | 436–436 | 663.60 | — |
| MongoDB | Q2 | concurrencia | 50000 | 12 | 0 | 0 | 429–429 | 1054.82 | — |
| MongoDB | Q2 | concurrencia | 50000 | 16 | 0 | 0 | 420–424 | 1400.69 [1376.83–1427.00] | — |
| MongoDB | Q2 | inicial | 50000 | 1 | 0 | 0 | 122–122 | 250.78 | — |
| MongoDB | Q2 | inicial | 100000 | 1 | 0 | 0 | 66–66 | 469.08 | — |
| MongoDB | Q2 | reanudado | 50000 | 1 | 0 | 0 | 122–122 | 251.49 [250.77–252.21] | — |
| MongoDB | Q2 | reanudado | 100000 | 1 | 0 | 0 | 66–66 | 467.13 | — |
| MongoDB | Q2 | reanudado | 200000 | 1 | 0 | 0 | 34–34 | 892.44 | — |
| MongoDB | Q2 | reanudado | 400000 | 1 | 0 | 0 | 10–11 | 3902.46 [3802.19–4537.95] | — |
| PostgreSQL | Q1 | concurrencia | 50000 | 1 | 0 | 0 | 150–151 | 2039.09 [2021.99–2056.20] | — |
| PostgreSQL | Q1 | concurrencia | 50000 | 5 | 0 | 0 | 545–554 | 3889.83 [3887.88–3913.71] | — |
| PostgreSQL | Q1 | inicial | 50000 | 1 | 0 | 0 | 148–150 | 2080.36 [2074.12–2086.60] | — |
| PostgreSQL | Q1 | inicial | 50000 | 5 | 0 | 0 | 547–547 | 3923.24 | — |
| PostgreSQL | Q1 | inicial | 100000 | 1 | 2 | 0 | 70–70 | 4689.36 | 1 × ValueError: Un cliente falló durante caliente (QueryCanceled). / 1 × ValueError: Un cliente falló durante completo (QueryCanceled). |
| PostgreSQL | Q1 | inicial | 125000 | 1 | 2 | 0 | — | — | 2 × ValueError: Un cliente falló durante caliente (QueryCanceled). |
| PostgreSQL | Q1 | inicial | 150000 | 1 | 2 | 0 | — | — | 2 × ValueError: Un cliente falló durante caliente (QueryCanceled). |
| PostgreSQL | Q1 | inicial | 200000 | 1 | 2 | 0 | — | — | 2 × ValueError: Un cliente falló durante listo (QueryCanceled). |
| PostgreSQL | Q2 | concurrencia | 50000 | 1 | 0 | 0 | 325–327 | 94.23 [94.17–94.30] | — |
| PostgreSQL | Q2 | concurrencia | 50000 | 5 | 0 | 0 | 1168–1182 | 198.66 [195.97–201.73] | — |
| PostgreSQL | Q2 | inicial | 50000 | 1 | 0 | 0 | 325–327 | 94.01 [93.99–94.04] | — |
| PostgreSQL | Q2 | inicial | 50000 | 5 | 0 | 1 | — | — | 1 × La Pi no volvió a la banda térmica inicial dentro del plazo. |
| PostgreSQL | Q2 | inicial | 100000 | 1 | 0 | 0 | 83–98 | 373.25 [373.11–374.85] | — |
| PostgreSQL | Q2 | inicial | 125000 | 1 | 2 | 0 | — | — | 2 × ValueError: Un cliente falló durante caliente (QueryCanceled). |
| PostgreSQL | Q2 | inicial | 150000 | 1 | 2 | 0 | — | — | 2 × ValueError: Un cliente falló durante caliente (QueryCanceled). |
| PostgreSQL | Q2 | inicial | 200000 | 1 | 2 | 0 | — | — | 2 × ValueError: Un cliente falló durante caliente (QueryCanceled). |
