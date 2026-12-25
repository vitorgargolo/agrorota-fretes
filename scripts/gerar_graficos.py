"""
Gera os gráficos do README (pasta imagens/) a partir do banco SQLite.

Como rodar, depois de montar_sqlite.py e analise_atrasos.py:
    python scripts/gerar_graficos.py
"""

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, MultipleLocator

RAIZ = Path(__file__).resolve().parent.parent
IMAGENS = RAIZ / "imagens"
IMAGENS.mkdir(exist_ok=True)
AZUL, LARANJA, CINZA, TEXTO, APOIO = "#257DE0", "#D1521A", "#A3A3A3", "#191919", "#5F5F5F"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

plt.rcParams.update({
    "font.size": 11, "text.color": TEXTO, "axes.labelcolor": APOIO, "xtick.color": APOIO, "ytick.color": APOIO,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#CFCFCF",
    "axes.grid": True, "grid.color": "#ECECEC", "axes.axisbelow": True,
})
pct = FuncFormatter(lambda x, _: f"{x:.0f}%")


def br(valor, casas=1):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def salvar(fig, titulo, nome):
    fig.suptitle(titulo, x=0.02, ha="left", fontsize=14, fontweight="bold")
    fig.savefig(IMAGENS / nome, dpi=150)
    plt.close(fig)


with sqlite3.connect(RAIZ / "dados" / "agrorota.db") as con:
    v = pd.read_sql("""SELECT v.*, r.tipo_destino, r.distancia_km FROM viagens v JOIN rotas r USING (cod_rota)
                       WHERE v.avaliada_sla = 1""", con, parse_dates=["data"])
v["ano"], v["mes"] = v["data"].dt.year, v["data"].dt.month
v["porto"], v["safra"] = v["tipo_destino"] == "Porto", v["periodo"] != "Entressafra"

# 1. SLA mensal de 2025: portos e demais destinos
sla = 100 * (1 - v[v["ano"] == 2025].pivot_table(index="mes", columns="porto", values="atrasada"))
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
for inicio, fim, nome in [(1, 3, "Safra de soja"), (6, 7, "Safra de milho")]:
    ax.axvspan(inicio - 0.5, fim + 0.5, color="#F2F2F0", lw=0)
    ax.text((inicio + fim) / 2, 103, nome, ha="center", va="top", color=APOIO)
for porto, cor, nome in [(False, AZUL, "Demais destinos"), (True, LARANJA, "Portos")]:
    ax.plot(MESES, sla[porto], color=cor, lw=2, marker="o", ms=6)
    ax.annotate(nome, (11, sla[porto].iloc[-1]), xytext=(12, 0), textcoords="offset points", va="center", color=cor, fontweight="bold")
ax.set_ylim(0, 104)
ax.set_xlim(-0.4, 13)
ax.yaxis.set_major_formatter(pct)
ax.set_ylabel("Entregas no prazo, 2025")
salvar(fig, "Na safra, quase metade das cargas para porto chega atrasada", "01-sla-porto-safra.png")

# 2. Horas a mais na safra, por etapa
g = v.groupby(["porto", "safra"])[["horas_carga", "horas_estrada", "horas_descarga"]].mean()
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
etapas = ["Carregamento", "Estrada", "Fila e descarga"]
for porto, cor, nome, desloc in [(True, LARANJA, "Portos", -0.2), (False, AZUL, "Demais destinos", 0.2)]:
    dif = (g.loc[(porto, True)] - g.loc[(porto, False)]).to_numpy()
    b = ax.bar([i + desloc for i in range(3)], dif, width=0.36, color=cor, label=nome)
    ax.bar_label(b, [f"{'+' if x > 0.05 else ''}{br(x)} h".replace("-", "−") for x in dif], padding=3)
ax.axhline(0, color=APOIO, lw=1)
ax.set_xticks(range(3), etapas)
ax.set_ylim(-1.5, 11)
ax.grid(axis="x", visible=False)
ax.set_ylabel("Horas a mais por viagem na safra")
ax.legend(frameon=False)
salvar(fig, "O tempo a mais da safra está na fila do destino, não na estrada", "02-onde-o-tempo-aumenta.png")

# 3. Motoristas: atraso bruto x horas acima do esperado
t = pd.read_csv(RAIZ / "docs" / "motoristas_ajustados.csv", sep=";", decimal=",", encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
grupos = [(t["porto_pct"] > 40, CINZA, "Mais de 40% das viagens para porto"),
          ((t["porto_pct"] <= 40) & (t["acima_do_esperado"] == "Não"), AZUL, "Demais motoristas"),
          (t["acima_do_esperado"] == "Sim", LARANJA, "Acima do esperado, com segurança estatística")]
for filtro, cor, nome in grupos:
    ax.scatter(t.loc[filtro, "atraso_medio_h"], t.loc[filtro, "ajustado_h"], s=70, color=cor, edgecolor="white", lw=1, label=nome)
for l in t[t["acima_do_esperado"] == "Sim"].itertuples():
    ax.annotate(l.nome_motorista, (l.atraso_medio_h, l.ajustado_h), xytext=(9, 0), textcoords="offset points", va="center")
virgula = FuncFormatter(lambda x, _: br(x))
ax.xaxis.set_major_locator(MultipleLocator(0.5))
ax.xaxis.set_major_formatter(virgula)
ax.yaxis.set_major_formatter(virgula)
ax.axhline(0, color=APOIO, lw=1)
ax.set_xlabel("Atraso médio por viagem, sem ajuste (h)")
ax.set_ylabel("Horas acima do esperado")
ax.legend(frameon=False, loc="lower right", fontsize=10)
salvar(fig, "Quem mais atrasa no ranking bruto é quem mais vai ao porto", "03-motoristas.png")

# 4. SLA por turno e distância
faixa = pd.cut(v["distancia_km"], [0, 250, 500, 2000], labels=["Até 250 km", "251 a 500 km", "Acima de 500 km"])
turno = (v["carregamento_programado"].str[11:13].astype(int) >= 13).rename("tarde")
s = 100 * (1 - v.groupby([faixa, turno], observed=True)["atrasada"].mean().unstack())
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
for tarde, cor, nome, desloc in [(False, AZUL, "Carregamento até 12h59", -0.2), (True, LARANJA, "Carregamento a partir das 13h", 0.2)]:
    b = ax.bar([i + desloc for i in range(3)], s[tarde], width=0.36, color=cor, label=nome)
    ax.bar_label(b, [br(x) + "%" for x in s[tarde]], padding=3)
ax.set_xticks(range(3), s.index)
ax.set_ylim(0, 118)
ax.set_yticks(range(0, 101, 20))
ax.yaxis.set_major_formatter(pct)
ax.grid(axis="x", visible=False)
ax.set_ylabel("Entregas no prazo, 2024 e 2025")
ax.legend(frameon=False, ncols=2, loc="upper left")
salvar(fig, "Nas rotas curtas, carregar à tarde derruba o prazo", "04-turno-carregamento.png")
print(f"Gráficos salvos em {IMAGENS}")
