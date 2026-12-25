"""
Limpa os dados brutos e monta o banco SQLite usado nas consultas SQL e no Python.

As regras são as mesmas aplicadas no Power Query do relatório, para que os
números do SQL e do Power BI possam ser comparados.

Como rodar, depois de gerar_dados.py:
    python scripts/montar_sqlite.py
"""

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos"
DESTINO = RAIZ / "dados" / "agrorota.db"
MOMENTOS = ["carregamento_programado", "saida_origem", "chegada_destino", "entrega_concluida"]
CUSTO_FIXO_HORA = 55  # R$ por hora de caminhão parado, informado pela controladoria
ler = {"sep": ";", "decimal": ",", "encoding": "utf-8-sig"}

# Cadastros
rotas = pd.read_csv(BRUTOS / "rotas.csv", **ler)
rotas["destino"] = rotas["destino"].replace({"Sao Simao": "São Simão"})
rotas["rota"] = rotas["origem"] + " > " + rotas["destino"]
motoristas = pd.read_csv(BRUTOS / "motoristas.csv", **ler)
motoristas["nome_motorista"] = motoristas["nome_motorista"].str.strip().str.title()
motoristas["vinculo"] = motoristas["vinculo"].replace({"AGREGADO": "Agregado"})
# Viagens sem motorista continuam na análise, ligadas a um cadastro "Não Informado"
motoristas.loc[len(motoristas)] = ["NAO_INFORMADO", "Não Informado", None, "Não Informado"]
veiculos = pd.read_csv(BRUTOS / "veiculos.csv", **ler)
veiculos["placa"] = veiculos["placa"].str.upper().str.replace("-", "", regex=False)
clientes = pd.read_csv(BRUTOS / "clientes.csv", **ler)
clima = pd.read_csv(BRUTOS / "clima.csv", **ler)

# Viagens
v = pd.read_csv(BRUTOS / "viagens.csv", **ler)
print(f"Linhas brutas: {len(v):,}")
v = v.drop_duplicates()
print(f"Sem duplicatas: {len(v):,}")
v["cod_motorista"] = v["cod_motorista"].fillna("NAO_INFORMADO")
# Datas em dois formatos. Cada um é convertido em separado: deixar o Pandas adivinhar troca dia e mês
for c in MOMENTOS:
    brasileiro = v[c].str.contains("/", na=False)
    v[c] = pd.to_datetime(v[c].where(brasileiro), format="%d/%m/%Y %H:%M").fillna(
        pd.to_datetime(v[c].where(~brasileiro), format="%Y-%m-%d %H:%M"))

# Chegada antes da saída: os dois horários foram trocados na digitação
trocadas = v["chegada_destino"] < v["saida_origem"]
v.loc[trocadas, ["saida_origem", "chegada_destino"]] = v.loc[trocadas, ["chegada_destino", "saida_origem"]].to_numpy()
# Peso em quilos: nenhum conjunto da frota leva mais de 49 toneladas
em_quilos = v["peso_t"] > 100
v.loc[em_quilos, "peso_t"] /= 1000
# Quilometragem com um zero a mais: a ida e a volta completas nunca passam de 2,2 vezes a rota
v = v.merge(rotas[["cod_rota", "distancia_km", "prazo_horas"]], on="cod_rota")
km_errado = v["km_rodado"] > 2.2 * v["distancia_km"]
v.loc[km_errado, "km_rodado"] /= 10
print(f"Horários trocados: {trocadas.sum()}, pesos em kg: {em_quilos.sum()}, km com zero a mais: {km_errado.sum()}")

# Colunas de tempo e de SLA
horas = lambda fim, inicio: ((v[fim] - v[inicio]).dt.total_seconds() / 3600).round(4)
v["horas_carga"] = horas("saida_origem", "carregamento_programado")
v["horas_estrada"] = horas("chegada_destino", "saida_origem")
v["horas_descarga"] = horas("entrega_concluida", "chegada_destino")
v["horas_total"] = horas("entrega_concluida", "carregamento_programado")
# Só entra no SLA a viagem concluída e com a hora de entrega registrada
v["avaliada_sla"] = ((v["status"] == "Concluída") & v["horas_total"].notna()).astype(int)
v["horas_atraso"] = np.where(v["avaliada_sla"] == 1, (v["horas_total"] - v["prazo_horas"]).clip(lower=0), np.nan)
v["atrasada"] = np.where(v["avaliada_sla"] == 1, (v["horas_atraso"] > 0).astype(int), np.nan)
v["custo_viagem"] = v[["custo_diesel", "custo_pedagio", "custo_manutencao", "custo_fixo"]].sum(axis=1, min_count=4).round(2)
v["custo_atraso"] = (v["multa_atraso"] + v["horas_atraso"] * CUSTO_FIXO_HORA).round(2)
mes = v["carregamento_programado"].dt.month
v["periodo"] = np.select([mes.isin([2, 3, 4]), mes.isin([7, 8])], ["Safra de soja", "Safra de milho"], "Entressafra")
v["data"] = v["carregamento_programado"].dt.strftime("%Y-%m-%d")
for c in MOMENTOS:
    v[c] = v[c].dt.strftime("%Y-%m-%d %H:%M")
v = v.drop(columns=["distancia_km", "prazo_horas"])

DESTINO.unlink(missing_ok=True)
with sqlite3.connect(DESTINO) as con:
    for nome, tabela in {"viagens": v, "rotas": rotas, "motoristas": motoristas, "veiculos": veiculos,
                         "clientes": clientes, "clima": clima}.items():
        tabela.to_sql(nome, con, index=False)
print(f"Viagens no banco: {len(v):,}, avaliadas no SLA: {v['avaliada_sla'].sum():,}")
