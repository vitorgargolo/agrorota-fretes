-- Pergunta: na safra, o tempo a mais aparece na origem, na estrada ou na descarga?
-- Compara a duração média de cada etapa entre a safra e a entressafra, por tipo de destino.
WITH etapas AS (
    SELECT
        r.tipo_destino,
        AVG(CASE WHEN v.periodo <> 'Entressafra' THEN v.horas_carga END)
            - AVG(CASE WHEN v.periodo = 'Entressafra' THEN v.horas_carga END)    AS dif_carga,
        AVG(CASE WHEN v.periodo <> 'Entressafra' THEN v.horas_estrada END)
            - AVG(CASE WHEN v.periodo = 'Entressafra' THEN v.horas_estrada END)  AS dif_estrada,
        AVG(CASE WHEN v.periodo <> 'Entressafra' THEN v.horas_descarga END)
            - AVG(CASE WHEN v.periodo = 'Entressafra' THEN v.horas_descarga END) AS dif_descarga,
        100.0 * (1 - AVG(CASE WHEN v.periodo = 'Entressafra' THEN v.atrasada END))  AS sla_entressafra,
        100.0 * (1 - AVG(CASE WHEN v.periodo <> 'Entressafra' THEN v.atrasada END)) AS sla_safra
    FROM viagens AS v
    JOIN rotas AS r ON r.cod_rota = v.cod_rota
    WHERE v.avaliada_sla = 1
    GROUP BY r.tipo_destino
)
SELECT
    tipo_destino,
    ROUND(sla_entressafra, 1) AS sla_entressafra_pct,
    ROUND(sla_safra, 1)       AS sla_safra_pct,
    ROUND(dif_carga, 1)       AS horas_a_mais_carga,
    ROUND(dif_estrada, 1)     AS horas_a_mais_estrada,
    ROUND(dif_descarga, 1)    AS horas_a_mais_descarga
FROM etapas
ORDER BY horas_a_mais_descarga DESC;
