-- Pergunta: o cumprimento do prazo está melhorando ou piorando?
-- Mostra o SLA de cada mês, a média móvel de 3 meses e a diferença para o mesmo mês do ano anterior.
WITH mensal AS (
    SELECT
        strftime('%Y-%m', data)   AS mes,
        COUNT(*)                  AS viagens,
        SUM(1 - atrasada)         AS no_prazo,
        SUM(custo_atraso)         AS custo_atraso
    FROM viagens
    WHERE avaliada_sla = 1
    GROUP BY strftime('%Y-%m', data)
)
SELECT
    mes,
    viagens,
    ROUND(100.0 * no_prazo / viagens, 1) AS sla_pct,
    -- Soma as viagens dos 3 meses antes de dividir, para não tirar média de percentuais
    ROUND(100.0 * SUM(no_prazo) OVER ultimos_3 / SUM(viagens) OVER ultimos_3, 1) AS sla_movel_3m_pct,
    ROUND(100.0 * no_prazo / viagens
        - LAG(100.0 * no_prazo / viagens, 12) OVER (ORDER BY mes), 1)            AS variacao_ano_pp,
    ROUND(custo_atraso, 2) AS custo_atraso
FROM mensal
WINDOW ultimos_3 AS (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
ORDER BY mes;
