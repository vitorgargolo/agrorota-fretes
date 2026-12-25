-- Pergunta: quais motoristas atrasam mais do que o esperado para as viagens que fazem?
-- O esperado é o desvio médio de prazo das viagens da mesma rota, no mesmo período e ano.
-- Desvio de prazo: horas totais menos o prazo contratado (negativo quando a entrega se adianta).
WITH viagem AS (
    SELECT
        v.cod_motorista,
        v.atrasada,
        v.horas_atraso,
        r.tipo_destino,
        v.horas_total - r.prazo_horas AS desvio,
        AVG(v.horas_total - r.prazo_horas) OVER (
            PARTITION BY v.cod_rota, v.periodo, strftime('%Y', v.data)
        ) AS desvio_esperado
    FROM viagens AS v
    JOIN rotas AS r ON r.cod_rota = v.cod_rota
    WHERE v.avaliada_sla = 1
),
motorista AS (
    SELECT
        m.nome_motorista,
        COUNT(*)                                                       AS viagens,
        100.0 * AVG(CASE WHEN tipo_destino = 'Porto' THEN 1 ELSE 0 END) AS porto_pct,
        100.0 * (1 - AVG(atrasada))                                    AS sla_pct,
        AVG(horas_atraso)                                              AS atraso_medio,
        AVG(desvio - desvio_esperado)                                  AS horas_acima_do_esperado
    FROM viagem
    JOIN motoristas AS m USING (cod_motorista)
    WHERE cod_motorista <> 'NAO_INFORMADO'
    GROUP BY cod_motorista, m.nome_motorista
    HAVING COUNT(*) >= 60
)
SELECT
    nome_motorista,
    viagens,
    ROUND(porto_pct, 1)                                   AS porto_pct,
    ROUND(sla_pct, 1)                                     AS sla_pct,
    ROUND(atraso_medio, 2)                                AS atraso_medio_h,
    RANK() OVER (ORDER BY atraso_medio DESC)              AS posicao_ranking_bruto,
    ROUND(horas_acima_do_esperado, 2)                     AS horas_acima_do_esperado,
    RANK() OVER (ORDER BY horas_acima_do_esperado DESC)   AS posicao_ranking_ajustado
FROM motorista
ORDER BY posicao_ranking_ajustado;
