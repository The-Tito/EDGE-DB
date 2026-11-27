SELECT id AS _id, (documento #>> '{resumen,imc}')::double precision AS imc
FROM visitas
WHERE estado = 'cerrada'
  AND fecha_utc >= '2026-01-01T00:00:00Z'
  AND fecha_utc < '2027-01-01T00:00:00Z'
ORDER BY imc DESC NULLS LAST, id
LIMIT 1000;
