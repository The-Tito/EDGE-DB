\set ON_ERROR_STOP on

-- Ejecutar también tras reiniciar el servidor para comprobar persistencia.
DO $validar$
DECLARE
    salida_q1 jsonb;
    salida_q2 jsonb;
BEGIN
    IF (SELECT count(*) FROM visitas) <> 6 THEN
        RAISE EXCEPTION 'Se esperaban seis visitas';
    END IF;

    SELECT jsonb_agg(jsonb_build_array(anio, farmaco, total, cantidad)
                     ORDER BY anio, farmaco)
    INTO salida_q1 FROM q1;
    IF salida_q1 IS DISTINCT FROM '[[2025,"A",50,1],[2026,"A",35,2],[2026,"B",50,1]]'::jsonb THEN
        RAISE EXCEPTION 'Salida inesperada de Q1: %', salida_q1;
    END IF;

    SELECT jsonb_agg(jsonb_build_array(id, imc) ORDER BY imc DESC NULLS LAST, id)
    INTO salida_q2 FROM q2;
    IF salida_q2 IS DISTINCT FROM '[[2,36],[3,36],[1,31]]'::jsonb THEN
        RAISE EXCEPTION 'Salida inesperada de Q2: %', salida_q2;
    END IF;
END
$validar$;

TABLE q1 ORDER BY anio, farmaco;
TABLE q2 ORDER BY imc DESC NULLS LAST, id;
