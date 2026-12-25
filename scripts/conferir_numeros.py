"""
Gera docs/numeros_de_conferencia.md com os totais calculados em SQL e as
estimativas usadas nas recomendações do README.

Servem para conferir o painel: cada número deve bater com a medida de mesmo
nome no Power BI, usando os mesmos filtros.

Como rodar, depois de montar_sqlite.py e analise_atrasos.py:
    python scripts/conferir_numeros.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
MEDIDAS = """COUNT(*), 100.0 * (1 - AVG(atrasada)), SUM(horas_atraso), SUM(custo_atraso), SUM(multa_atraso),
    SUM(custo_viagem) / SUM(km_rodado), AVG(horas_descarga)"""
VISOES = [
    ("Total por ano", "Ano", "strftime('%Y', data)", "1 = 1"),
    ("Tipo de destino em 2025", "Tipo de destino", "tipo_destino", "data >= '2025-01-01'"),
    ("Período em 2025", "Período", "periodo", "data >= '2025-01-01'"),
    ("Rotas em 2025", "Rota", "rota", "data >= '2025-01-01'"),
    ("Portos na safra, por ano", "Ano", "strftime('%Y', data)", "tipo_destino = 'Porto' AND periodo <> 'Entressafra'"),
]


def br(valor, casas):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


texto = ["# Números de conferência", "",
         "Calculados em SQL sobre `dados/agrorota.db`, só com viagens avaliadas no SLA. Compare com as medidas do Power BI, "
         "usando os mesmos filtros.", ""]
with sqlite3.connect(RAIZ / "dados" / "agrorota.db") as con:
    for titulo, rotulo, campo, filtro in VISOES:
        texto += [f"## {titulo}", "",
                  f"| {rotulo} | Viagens | SLA % | Horas de Atraso | Custo do Atraso (R$) | Multas (R$) | Custo por Km (R$) | Horas na Descarga |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        consulta = f"""SELECT {campo}, {MEDIDAS} FROM viagens JOIN rotas USING (cod_rota)
                       WHERE avaliada_sla = 1 AND {filtro} GROUP BY 1 ORDER BY 1"""
        for nome, n, sla, h, custo, multa, km, desc in con.execute(consulta):
            texto.append(f"| {nome} | {br(n, 0)} | {br(sla, 1)} | {br(h, 0)} | {br(custo, 0)} | {br(multa, 0)} | {br(km, 2)} | {br(desc, 1)} |")
        texto.append("")

    # Estimativas das recomendações, com o volume de 2025
    porto = dict(((a), (n, c)) for a, n, c in con.execute(
        """SELECT strftime('%Y', data), COUNT(*), AVG(custo_atraso) FROM viagens JOIN rotas USING (cod_rota)
           WHERE avaliada_sla = 1 AND tipo_destino = 'Porto' AND periodo <> 'Entressafra' GROUP BY 1"""))
    fila = porto["2025"][0] * (porto["2025"][1] - porto["2024"][1])
    curtas = dict(((t), (n, c)) for t, n, c in con.execute(
        """SELECT CAST(strftime('%H', carregamento_programado) AS INTEGER) >= 13, COUNT(*), AVG(custo_atraso)
           FROM viagens JOIN rotas USING (cod_rota)
           WHERE avaliada_sla = 1 AND distancia_km <= 250 AND data >= '2025-01-01' GROUP BY 1"""))
    manha = curtas[1][0] * (curtas[1][1] - curtas[0][1])
    ajuste = pd.read_csv(RAIZ / "docs" / "motoristas_ajustados.csv", sep=";", decimal=",", encoding="utf-8-sig")
    alvo = ajuste[ajuste["acima_do_esperado"] == "Sim"]
    n25 = dict(con.execute("""SELECT nome_motorista, COUNT(*) FROM viagens JOIN motoristas USING (cod_motorista)
                              WHERE avaliada_sla = 1 AND data >= '2025-01-01' GROUP BY 1"""))
    tempo = sum(l.ajustado_h * n25[l.nome_motorista] * 55 for l in alvo.itertuples())

texto += ["## Estimativas das recomendações", "",
          "| Recomendação | Conta | Valor (R$ por ano) |", "| --- | --- | ---: |",
          f"| Fila dos portos na safra de volta ao nível de 2024 | {porto['2025'][0]} viagens x (R$ {br(porto['2025'][1], 2)} - R$ {br(porto['2024'][1], 2)}) | {br(fila, 0)} |",
          f"| Rotas de até 250 km carregadas pela manhã | {br(curtas[1][0], 0)} viagens x (R$ {br(curtas[1][1], 2)} - R$ {br(curtas[0][1], 2)}) | {br(manha, 0)} |",
          f"| {len(alvo)} motoristas no ritmo dos demais | horas acima do esperado x viagens de 2025 x R$ 55 por hora | {br(tempo, 0)} |", ""]
destino = RAIZ / "docs" / "numeros_de_conferencia.md"
destino.write_text("\n".join(texto), encoding="utf-8")
print("\n".join(texto))
