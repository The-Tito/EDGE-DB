CREATE TABLE visitas (
    documento jsonb NOT NULL,
    id bigint GENERATED ALWAYS AS ((documento->>'_id')::bigint) STORED PRIMARY KEY,
    estado text GENERATED ALWAYS AS (documento->>'estado') STORED NOT NULL,
    fecha_utc text COLLATE "C" GENERATED ALWAYS AS (documento->>'fecha') STORED NOT NULL
);
