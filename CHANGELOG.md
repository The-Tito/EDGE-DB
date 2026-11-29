# Cambios

## v1.0.3 · 2026-11-28 · Entrega final

- **Portada:** el reporte se marca como «Entrega final, versión 1.0.3» y se retira la frase de revisión
  pendiente (D-62).
- **Enlaces:** los enlaces del reporte apuntan a la etiqueta `v1.0.3` en vez de a `develop`, para que
  siempre muestren la versión entregada.
- **Runbook:** clona la etiqueta más reciente. Las cifras, los datos y el código no cambian.

## v1.0.2 · 2026-11-28 · CSV único de mediciones

- **CSV de mediciones** (playbook §12.1): `results/processed/edge-a-20261127-v2.csv` reúne las 80
  corridas con las 35 columnas de §12.2. Lo genera `runner/exportar_csv.py` desde los `matriz.csv` de la
  campaña (D-61).
- El reporte y los datos crudos no cambian.

## v1.0.1 · 2026-11-28 · Registros de la entrega

Solo documentación. El reporte, los datos y el código no cambian.

- **Bitácora:** entradas de las correcciones del reporte (D-51 a D-55), de la preparación del
  repositorio (D-56) y del release v1.0.0.
- **Registro de IA:** entrada del release y de la publicación del repositorio, y fila del modelo usado
  en la sesión de entrega en `ia/modelos.md`.

## v1.0.0 · 2026-11-28 · Entrega

Primera versión completa del experimento: MongoDB 7.0.40 y PostgreSQL 17.12 JSONB en la Raspberry A, una
Raspberry Pi Zero 2 W con carcasa disipadora.

- **Matriz formal:** 16 celdas y 80 corridas válidas, cinco por celda, con las 35 columnas del playbook
  §12.2 (`results/raw/matriz/edge-a-20261127-v2`).
- **Ensayos adicionales:** capacidad por volumen y concurrencia, presión de memoria y OOM, cada uno con su
  anexo en `report/`.
- **Reporte:** análisis en tres niveles, exploratorio, descriptivo y diagnóstico (`report/main.pdf`, 13
  páginas). Sus cifras se generan desde `results/` con `report/generar.py`.
- **Reproducibilidad:** el corpus se regenera con semilla fija y sus huellas; `protocol/runbook-dia-pi.md`
  describe cómo repetir la matriz formal en la placa (D-57).
- **Trazabilidad:**
  - decisiones D-01 a D-60, ADR-001 a ADR-010 y el grafo `context/kg.json`, sin tareas ni decisiones
    abiertas;
  - bitácora con las preguntas «Para defender» de cada cierre;
  - registro del uso de IA en `ia/`.
- **Limitaciones declaradas:**
  - una sola placa (D-52);
  - sin medición de energía (DV-02) ni de la temperatura ambiente;
  - runbook no reensayado en la placa (D-57).
