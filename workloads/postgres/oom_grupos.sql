WITH grupos AS MATERIALIZED (
    SELECT documento->>'paciente_id' AS paciente,
           left(fecha_utc, 10) AS dia,
           count(*) AS visitas,
           min(documento::text COLLATE "C") AS muestra
    FROM visitas
    WHERE id <= %s
    GROUP BY 1, 2
)
SELECT count(*) AS grupos, sum(visitas)::bigint AS visitas,
       sum(octet_length(muestra)) AS bytes_muestra
FROM grupos;
