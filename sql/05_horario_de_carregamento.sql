-- Pergunta: carregar à tarde aumenta o atraso?
-- Compara o SLA dos carregamentos marcados até 12h59 e a partir das 13h, por faixa de distância.
WITH faixa AS (
    SELECT
        CASE WHEN r.distancia_km <= 250 THEN '1. Até 250 km'
             WHEN r.distancia_km <= 500 THEN '2. De 251 a 500 km'
             ELSE '3. Acima de 500 km' END AS distancia,
        CASE WHEN CAST(strftime('%H', v.carregamento_programado) AS INTEGER) < 13
             THEN 'manha' ELSE 'tarde' END AS turno,
        v.atrasada,
        v.custo_atraso
    FROM viagens AS v
    JOIN rotas AS r ON r.cod_rota = v.cod_rota
    WHERE v.avaliada_sla = 1
)
SELECT
    distancia,
    SUM(turno = 'manha')                                                        AS viagens_manha,
    SUM(turno = 'tarde')                                                        AS viagens_tarde,
    ROUND(100.0 * (1 - AVG(CASE WHEN turno = 'manha' THEN atrasada END)), 1)    AS sla_manha_pct,
    ROUND(100.0 * (1 - AVG(CASE WHEN turno = 'tarde' THEN atrasada END)), 1)    AS sla_tarde_pct,
    ROUND(AVG(CASE WHEN turno = 'manha' THEN custo_atraso END), 2)              AS custo_medio_manha,
    ROUND(AVG(CASE WHEN turno = 'tarde' THEN custo_atraso END), 2)              AS custo_medio_tarde
FROM faixa
GROUP BY distancia
ORDER BY distancia;
