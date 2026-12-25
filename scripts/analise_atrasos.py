"""
Correlação e regressão linear: o que explica o desvio de prazo das viagens?

Desvio de prazo = horas totais da viagem menos o prazo contratado. É melhor que
as horas de atraso para a regressão, porque também mede o quanto uma entrega se
adiantou, em vez de zerar todas as viagens no prazo.

O modelo usa só o que já se sabe quando a viagem é programada (rota, época do
ano, horário, chuva prevista, idade do caminhão). As horas de fila ficam de
fora: elas fazem parte do próprio atraso e explicariam tudo sem ensinar nada.

Como rodar, depois de montar_sqlite.py:
    python scripts/analise_atrasos.py

Resultados em docs/resultados_regressao.md e docs/motoristas_ajustados.csv.
"""

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAIZ = Path(__file__).resolve().parent.parent
CONSULTA = """
    SELECT v.id_viagem, v.data, v.cod_veiculo, v.cod_motorista, v.periodo, v.horas_carga, v.horas_estrada,
           v.horas_descarga, v.horas_atraso, v.atrasada, v.horas_total - r.prazo_horas AS desvio_prazo,
           CAST(strftime('%H', v.carregamento_programado) AS INTEGER) AS hora_programada,
           r.cod_rota, r.tipo_destino, r.distancia_km, r.km_nao_pavimentado, c.chuva_mm, m.nome_motorista,
           CAST(strftime('%Y', v.data) AS INTEGER) AS ano,
           CAST(strftime('%Y', v.data) AS INTEGER) - ve.ano_fabricacao AS idade_caminhao
    FROM viagens v
    JOIN rotas r USING (cod_rota)
    JOIN veiculos ve USING (cod_veiculo)
    JOIN motoristas m USING (cod_motorista)
    JOIN clima c ON c.data = v.data
    WHERE v.avaliada_sla = 1
    ORDER BY v.id_viagem
"""


def carregar():
    with sqlite3.connect(RAIZ / "dados" / "agrorota.db") as con:
        d = pd.read_sql(CONSULTA, con)
    d["safra"] = (d["periodo"] != "Entressafra").astype(int)
    d["porto"] = (d["tipo_destino"] == "Porto").astype(int)
    d["porto_safra"] = d["porto"] * d["safra"]
    d["porto_safra_2025"] = d["porto_safra"] * (d["ano"] == 2025)
    d["tarde"] = (d["hora_programada"] >= 13).astype(int)
    d["curta_tarde"] = d["tarde"] * (d["distancia_km"] <= 250)
    d["chuva_10mm"] = d["chuva_mm"] / 10
    return d


# C(cod_rota) cria uma variável 0/1 por rota: cada rota tem o seu próprio nível de partida
FORMULA = ("desvio_prazo ~ C(cod_rota) + safra + porto_safra + porto_safra_2025 + tarde + curta_tarde"
           " + chuva_10mm + idade_caminhao")
ROTULOS = {
    "safra": "Safra, em destinos que não são porto",
    "porto_safra": "Adicional de porto na safra",
    "porto_safra_2025": "Adicional de porto na safra, só em 2025",
    "tarde": "Carregamento a partir das 13h, rotas acima de 250 km",
    "curta_tarde": "Adicional do carregamento à tarde em rotas de até 250 km",
    "chuva_10mm": "Cada 10 mm de chuva no dia do carregamento",
    "idade_caminhao": "Cada ano de idade do caminhão",
}


def ajustar(d):
    """Mínimos quadrados, com erro padrão que admite viagens do mesmo caminhão parecidas entre si."""
    return smf.ols(FORMULA, data=d).fit(cov_type="cluster", cov_kwds={"groups": d["cod_veiculo"]})


def motoristas_ajustados(d, modelo):
    """Média do que sobrou sem explicação (resíduo) por motorista, com intervalo de confiança."""
    g = d.assign(residuo=modelo.resid).query("cod_motorista != 'NAO_INFORMADO'").groupby("nome_motorista")
    t = g.agg(viagens=("residuo", "size"), porto_pct=("porto", lambda x: 100 * x.mean()),
              sla_pct=("atrasada", lambda x: 100 * (1 - x.mean())), atraso_medio_h=("horas_atraso", "mean"),
              ajustado_h=("residuo", "mean"), erro=("residuo", "sem"))
    t = t[t["viagens"] >= 60]
    # Com cerca de 60 motoristas, 95% de confiança daria uns 3 alarmes falsos. O fator 3,3 corrige isso.
    t["minimo_h"], t["maximo_h"] = t["ajustado_h"] - 3.3 * t["erro"], t["ajustado_h"] + 3.3 * t["erro"]
    t["acima_do_esperado"] = np.where(t["minimo_h"] > 0, "Sim", "Não")
    t["posicao_bruta"] = t["atraso_medio_h"].rank(ascending=False).astype(int)
    return t.drop(columns="erro").sort_values("ajustado_h", ascending=False)


def br(x, casas=2):
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


if __name__ == "__main__":
    d = carregar()
    modelo = ajustar(d)

    # Teste em viagens que o modelo não viu
    sorteio = np.random.default_rng(42).random(len(d)) < 0.8
    treino, teste = d[sorteio], d[~sorteio]
    previsto = smf.ols(FORMULA, data=treino).fit().predict(teste)
    erro_modelo = (teste["desvio_prazo"] - previsto).abs().mean()
    media_rota = teste["cod_rota"].map(treino.groupby("cod_rota")["desvio_prazo"].mean())
    erro_base = (teste["desvio_prazo"] - media_rota).abs().mean()

    ic = modelo.conf_int()
    txt = ["# Resultados da correlação e da regressão", "",
           f"Base: {br(len(d), 0)} viagens avaliadas no SLA. Gerado por `scripts/analise_atrasos.py`.", "",
           "## Correlação com o desvio de prazo", "",
           "Coeficiente de Pearson: de -1 a 1, e perto de zero quando não há relação linear.", "",
           "| Variável | Todas as viagens | Só portos |", "| --- | ---: | ---: |"]
    nomes = {"horas_descarga": "Horas na descarga", "horas_carga": "Horas no carregamento", "horas_estrada": "Horas na estrada",
             "safra": "Viagem na safra", "tarde": "Carregamento à tarde", "chuva_mm": "Chuva no dia (mm)",
             "idade_caminhao": "Idade do caminhão", "distancia_km": "Distância da rota"}
    for c, nome in nomes.items():
        r1 = d[c].corr(d["desvio_prazo"])
        p = d[d["porto"] == 1]
        txt.append(f"| {nome} | {br(r1)} | {br(p[c].corr(p['desvio_prazo']))} |")
    txt += ["", "## Regressão linear múltipla", "",
            "Efeito de cada fator em horas, com os demais mantidos iguais. Cada rota tem seu próprio nível de partida.", "",
            "| Fator | Efeito (h) | Intervalo de 95% | Valor p |", "| --- | ---: | ---: | ---: |"]
    for c, nome in ROTULOS.items():
        p = modelo.pvalues[c]
        txt.append(f"| {nome} | {br(modelo.params[c])} | {br(ic.loc[c, 0])} a {br(ic.loc[c, 1])} | "
                   f"{'< 0,001' if p < 0.001 else br(p, 3)} |")
    txt += ["", f"- R²: {br(modelo.rsquared)}. O modelo explica essa parte da variação. O restante vem de fatores que a base não tem.",
            f"- Erro médio em viagens não vistas: {br(erro_modelo, 1)} h, contra {br(erro_base, 1)} h de quem usa só a média da rota.",
            "- Os efeitos são associações estimadas em dados históricos, e não prova de causa.", ""]
    t = motoristas_ajustados(d, modelo)
    alvo = t[t["acima_do_esperado"] == "Sim"]
    txt += ["## Motoristas acima do esperado", "",
            "Horas por viagem que o modelo não explica. A lista só traz quem fica acima de zero mesmo no limite inferior do intervalo.", "",
            "| Motorista | Viagens | % em porto | Posição no ranking bruto | Horas acima do esperado | Intervalo |",
            "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for nome, l in alvo.iterrows():
        txt.append(f"| {nome} | {l.viagens:.0f} | {br(l.porto_pct, 1)} | {l.posicao_bruta:.0f} | {br(l.ajustado_h)} | {br(l.minimo_h)} a {br(l.maximo_h)} |")
    topo = t.nsmallest(10, "posicao_bruta")
    txt += ["", f"Dos 10 motoristas com maior atraso médio bruto, {(topo['porto_pct'] > 40).sum()} fazem mais de 40% das viagens para porto "
                f"e {(topo['acima_do_esperado'] == 'Sim').sum()} fica(m) de fato acima do esperado.", ""]
    (RAIZ / "docs" / "resultados_regressao.md").write_text("\n".join(txt), encoding="utf-8")
    t.round(3).to_csv(RAIZ / "docs" / "motoristas_ajustados.csv", sep=";", decimal=",", encoding="utf-8-sig", lineterminator="\n")
    print("\n".join(txt))
