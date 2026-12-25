-- Pergunta: quanto o caminhão antigo encarece o quilômetro rodado?
-- Compara custo por km e consumo por idade do veículo dentro de cada tipo de conjunto,
-- porque um rodotrem gasta mais que uma carreta em qualquer idade.
WITH base AS (
    SELECT
        ve.tipo,
        CASE WHEN CAST(strftime('%Y', v.data) AS INTEGER) - ve.ano_fabricacao <= 10
             THEN '1. Até 10 anos' ELSE '2. Mais de 10 anos' END AS idade,
        v.*
    FROM viagens AS v
    JOIN veiculos AS ve ON ve.cod_veiculo = v.cod_veiculo
    WHERE v.avaliada_sla = 1
      AND v.data >= '2025-01-01'
),
resumo AS (
    SELECT
        tipo,
        idade,
        COUNT(DISTINCT cod_veiculo)            AS veiculos,
        SUM(km_rodado)                         AS km,
        SUM(custo_viagem) / SUM(km_rodado)     AS custo_km,
        SUM(custo_diesel) / SUM(km_rodado)     AS diesel_km,
        SUM(custo_manutencao) / SUM(km_rodado) AS manutencao_km,
        SUM(km_rodado) / SUM(litros_diesel)    AS km_por_litro
    FROM base
    GROUP BY tipo, idade
)
SELECT
    tipo,
    idade,
    veiculos,
    CAST(km AS INTEGER)      AS km_rodado,
    ROUND(custo_km, 2)       AS custo_por_km,
    ROUND(diesel_km, 2)      AS diesel_por_km,
    ROUND(manutencao_km, 2)  AS manutencao_por_km,
    ROUND(km_por_litro, 2)   AS km_por_litro,
    ROUND(custo_km - FIRST_VALUE(custo_km) OVER (PARTITION BY tipo ORDER BY idade), 2) AS diferenca_por_km
FROM resumo
ORDER BY tipo, idade;
