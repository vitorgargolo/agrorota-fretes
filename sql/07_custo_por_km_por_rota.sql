-- Pergunta: em quais rotas o custo por km subiu mais de 2024 para 2025?
-- Usa LAG para trazer o ano anterior para a mesma linha.
WITH anual AS (
    SELECT
        r.rota,
        r.tipo_destino,
        CAST(strftime('%Y', v.data) AS INTEGER)       AS ano,
        SUM(v.custo_viagem) / SUM(v.km_rodado)        AS custo_km,
        100.0 * SUM(v.km_vazio) / SUM(v.km_rodado)    AS vazio_pct
    FROM viagens AS v
    JOIN rotas AS r ON r.cod_rota = v.cod_rota
    WHERE v.avaliada_sla = 1
    GROUP BY r.rota, r.tipo_destino, strftime('%Y', v.data)
),
comparado AS (
    SELECT
        *,
        LAG(custo_km) OVER (PARTITION BY rota ORDER BY ano) AS custo_km_anterior
    FROM anual
)
SELECT
    rota,
    tipo_destino,
    ROUND(custo_km_anterior, 2)                          AS custo_km_2024,
    ROUND(custo_km, 2)                                   AS custo_km_2025,
    ROUND(100.0 * (custo_km / custo_km_anterior - 1), 1) AS variacao_pct,
    ROUND(vazio_pct, 1)                                  AS km_vazio_pct
FROM comparado
WHERE ano = 2025
ORDER BY variacao_pct DESC;
