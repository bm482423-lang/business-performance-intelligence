-- QUALITY: o registo de tudo o que não estava bem nos dados.
DROP SCHEMA IF EXISTS quality CASCADE;
CREATE SCHEMA quality;

CREATE TABLE quality.registo_erros (
    id_erro     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tabela      text   NOT NULL,
    linha       bigint NOT NULL,            -- linha no ficheiro de origem
    chave       text,
    regra       text   NOT NULL,
    gravidade   text   NOT NULL CHECK (gravidade IN ('ERRO', 'AVISO')),
    detalhe     text,
    decisao     text   NOT NULL,            -- o que foi feito à linha
    registado_em timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON quality.registo_erros (tabela, linha);

-- Conversões que devolvem vazio em vez de parar o carregamento.
-- Uma data como 2024-02-30 tem o formato certo mas não existe.
CREATE FUNCTION quality.para_data(t text) RETURNS date LANGUAGE sql STABLE AS $$
    SELECT CASE WHEN t ~ '^\d{4}-\d{2}-\d{2}$' AND pg_input_is_valid(t, 'date') THEN t::date END
$$;
CREATE FUNCTION quality.para_numero(t text) RETURNS numeric LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE WHEN t ~ '^-?\d+(\.\d+)?$' THEN t::numeric END
$$;
CREATE FUNCTION quality.para_inteiro(t text) RETURNS integer LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE WHEN t ~ '^-?\d{1,9}$' THEN t::integer END
$$;
