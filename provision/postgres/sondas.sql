\set ON_ERROR_STOP on
SET TIME ZONE 'UTC';

CREATE TABLE visitas (
    id integer PRIMARY KEY,
    fecha timestamptz NOT NULL,
    documento jsonb NOT NULL
);

INSERT INTO visitas (id, fecha, documento) VALUES
    (1, '2026-01-01', '{"estado":"cerrada","resumen":{"imc":31},"medicamentos":[
        {"farmaco":"A","duracion_dias":60,"dosis_mg":10,"tomas_por_dia":2},
        {"farmaco":"B","duracion_dias":59,"dosis_mg":80,"tomas_por_dia":2}]}'),
    (2, '2026-06-01', '{"estado":"cerrada","resumen":{"imc":36},"medicamentos":[
        {"farmaco":"A","duracion_dias":90,"dosis_mg":5,"tomas_por_dia":3},
        {"farmaco":"B","duracion_dias":61,"dosis_mg":50,"tomas_por_dia":1}]}'),
    (3, '2026-08-01', '{"estado":"cerrada","resumen":{"imc":36},"medicamentos":[]}'),
    (4, '2026-09-01', '{"estado":"abierta","resumen":{"imc":90},"medicamentos":[]}'),
    (5, '2025-12-31', '{"estado":"cerrada","resumen":{"imc":92},"medicamentos":[
        {"farmaco":"A","duracion_dias":75,"dosis_mg":25,"tomas_por_dia":2}]}'),
    (6, '2027-01-01', '{"estado":"cerrada","resumen":{"imc":95},"medicamentos":[]}');

CREATE VIEW q1 AS
SELECT extract(year FROM fecha AT TIME ZONE 'UTC')::integer AS anio,
       medicamento->>'farmaco' AS farmaco,
       sum((medicamento->>'dosis_mg')::numeric *
           (medicamento->>'tomas_por_dia')::integer) AS total,
       count(*) AS cantidad
FROM visitas
CROSS JOIN LATERAL jsonb_array_elements(documento->'medicamentos') AS medicamento
WHERE (medicamento->>'duracion_dias')::integer >= 60
GROUP BY anio, farmaco;

CREATE VIEW q2 AS
SELECT id, (documento #>> '{resumen,imc}')::numeric AS imc
FROM visitas
WHERE documento->>'estado' = 'cerrada'
  AND fecha >= TIMESTAMPTZ '2026-01-01 00:00:00+00'
  AND fecha < TIMESTAMPTZ '2027-01-01 00:00:00+00'
ORDER BY imc DESC NULLS LAST, id
LIMIT 1000;

ANALYZE visitas;
