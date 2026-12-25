-- Pergunta: quais rotas concentram o custo dos atrasos em 2025?
-- Ordena as rotas pelo custo do atraso e calcula o percentual acumulado (Pareto).
WITH rota AS (
    SELECT
        r.rota,
        r.tipo_destino,
        COUNT(*)              AS viagens,
        AVG(v.atrasada)       AS taxa_atraso,
        SUM(v.horas_atraso)   AS horas_atraso,
        SUM(v.custo_atraso)   AS custo_atraso
    FROM viagens AS v
    JOIN rotas AS r ON r.cod_rota = v.cod_rota
    WHERE v.avaliada_sla = 1
      AND v.data >= '2025-01-01'
    GROUP BY r.cod_rota, r.rota, r.tipo_destino
)
SELECT
    RANK() OVER (ORDER BY custo_atraso DESC) AS posicao,
    rota,
    tipo_destino,
    viagens,
    ROUND(100.0 * (1 - taxa_atraso), 1)      AS sla_pct,
    ROUND(horas_atraso, 0)                   AS horas_atraso,
    ROUND(custo_atraso, 2)                   AS custo_atraso,
    ROUND(100.0 * SUM(custo_atraso) OVER (ORDER BY custo_atraso DESC, rota)
        / SUM(custo_atraso) OVER (), 1)      AS acumulado_pct
FROM rota
ORDER BY posicao;
