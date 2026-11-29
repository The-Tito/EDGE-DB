WITH dosis AS (
    SELECT left(fecha_utc, 4)::integer AS anio,
           (medicamento->>'farmaco') COLLATE "C" AS farmaco,
           (medicamento->>'dosis_mg')::integer *
           (medicamento->>'tomas_por_dia')::integer AS dosis_diaria
    FROM visitas
    CROSS JOIN LATERAL jsonb_array_elements(documento->'medicamentos') AS medicamento
    WHERE (medicamento->>'duracion_dias')::integer >= 60
)
SELECT anio, farmaco, sum(dosis_diaria) AS suma,
       avg(dosis_diaria::double precision) AS promedio, count(*) AS conteo
FROM dosis
GROUP BY anio, farmaco
ORDER BY anio, farmaco;
