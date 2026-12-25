-- Pergunta: quanto tempo de espera no destino poderia virar cobrança de estadia em 2025?
-- A Lei 11.442/2007 (art. 11) dá 5 horas para carga e descarga, contadas da chegada ao destino.
-- Depois disso, é devido um valor por tonelada e por hora. O parâmetro usa R$ 2,41, estimado a
-- partir do valor de R$ 2,50 vigente em 2026 e do reajuste de 3,76% informado pela ANTT.
-- É um potencial: a cobrança depende do contrato e do registro de chegada de cada viagem.
WITH parametro AS (
    SELECT 5.0 AS horas_livres, 2.41 AS valor_tonelada_hora
),
espera AS (
    SELECT
        r.tipo_destino,
        v.multa_atraso,
        v.peso_t,
        MAX(v.horas_descarga - p.horas_livres, 0) AS horas_excedentes,
        p.valor_tonelada_hora
    FROM viagens AS v
    JOIN rotas AS r ON r.cod_rota = v.cod_rota
    CROSS JOIN parametro AS p
    WHERE v.avaliada_sla = 1
      AND v.data >= '2025-01-01'
)
SELECT
    tipo_destino,
    COUNT(*)                                                        AS viagens,
    SUM(horas_excedentes > 0)                                       AS viagens_com_excedente,
    ROUND(SUM(horas_excedentes), 0)                                 AS horas_excedentes,
    ROUND(SUM(horas_excedentes * peso_t * valor_tonelada_hora), 2)  AS estadia_potencial,
    ROUND(SUM(multa_atraso), 2)                                     AS multas_pagas
FROM espera
GROUP BY tipo_destino
ORDER BY estadia_potencial DESC;
