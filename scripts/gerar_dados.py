"""
Gera a base fictícia do projeto: AgroRota Transportes, de Rio Verde (GO).

Cria 6 arquivos CSV (separador ";" e decimal ",", padrão brasileiro) em
dados/brutos: viagens.csv, rotas.csv, motoristas.csv, veiculos.csv,
clientes.csv e clima.csv.

Cada caminhão é simulado em sequência: a próxima viagem só começa depois da
entrega anterior e do retorno. Assim, nenhum veículo ou motorista aparece em
dois lugares ao mesmo tempo. A base também traz, de propósito, os problemas de
qualidade tratados em montar_sqlite.py.

Como rodar, dentro da pasta do projeto:
    pip install -r requirements.txt
    python scripts/gerar_dados.py

A semente aleatória é fixa (SEED), então o resultado é sempre o mesmo.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

PASTA_SAIDA = Path(__file__).resolve().parent.parent / "dados" / "brutos"
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

INICIO, FIM = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31 23:59")
CUSTO_FIXO_HORA = 55.0  # motorista, seguro, depreciação e administração, por hora de ciclo
PICO = {2: "soja", 3: "soja", 4: "soja", 7: "milho", 8: "milho"}  # meses de escoamento da safra


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------
def cnpj_valido(base12: str) -> str:
    """Calcula os 2 dígitos verificadores e devolve o CNPJ formatado."""

    def digito(numeros, pesos):
        resto = sum(int(n) * p for n, p in zip(numeros, pesos)) % 11
        return "0" if resto < 2 else str(11 - resto)

    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    d1 = digito(base12, p1)
    d2 = digito(base12 + d1, [6] + p1)
    s = base12 + d1 + d2
    return f"{s[:2]}.{s[2:5]}.{s[5:8]}/{s[8:12]}-{s[12:]}"


def horas_de_estrada(km, velocidade):
    """Tempo de viagem com 11 horas de descanso a cada 9 horas ao volante."""
    direcao = km / velocidade
    return direcao + 11 * np.floor(direcao / 9)


# ---------------------------------------------------------------------------
# Rotas: distâncias aproximadas, apenas para dar realismo
# ---------------------------------------------------------------------------
colunas = ["cod_rota", "origem", "uf_origem", "destino", "uf_destino", "tipo_destino", "distancia_km",
           "km_nao_pavimentado", "pedagio_viagem"]
rotas = pd.DataFrame(
    [
        ["R01", "Rio Verde", "GO", "Santos", "SP", "Porto", 960, 8, 780.0],
        ["R02", "Rio Verde", "GO", "Paranaguá", "PR", "Porto", 1190, 8, 860.0],
        ["R03", "Jataí", "GO", "Santos", "SP", "Porto", 1050, 14, 780.0],
        ["R04", "Rio Verde", "GO", "São Simão", "GO", "Terminal hidroviário", 165, 10, 0.0],
        ["R05", "Quirinópolis", "GO", "São Simão", "GO", "Terminal hidroviário", 80, 16, 0.0],
        ["R06", "Rio Verde", "GO", "Araguari", "MG", "Terminal ferroviário", 370, 8, 95.0],
        ["R07", "Mineiros", "GO", "Rondonópolis", "MT", "Terminal ferroviário", 310, 22, 70.0],
        ["R08", "Rio Verde", "GO", "Itumbiara", "GO", "Indústria", 205, 6, 0.0],
        ["R09", "Santa Helena de Goiás", "GO", "Goiânia", "GO", "Indústria", 205, 12, 45.0],
        ["R10", "Jataí", "GO", "Uberlândia", "MG", "Indústria", 420, 14, 60.0],
        ["R11", "Rio Verde", "GO", "Anápolis", "GO", "Indústria", 290, 6, 45.0],
        ["R12", "Montividiu", "GO", "Rio Verde", "GO", "Armazém", 50, 24, 0.0],
        ["R13", "Paraúna", "GO", "Rio Verde", "GO", "Armazém", 120, 35, 0.0],
        ["R14", "Caiapônia", "GO", "Jataí", "GO", "Armazém", 160, 42, 0.0],
    ],
    columns=colunas,
)
franquia_descarga = {"Porto": 12, "Terminal hidroviário": 8, "Terminal ferroviário": 9, "Indústria": 7, "Armazém": 6}
# Prazo contratual: 4 h para carregar + estrada a 55 km/h + janela de descarga + folga
prazo = 4 + horas_de_estrada(rotas["distancia_km"], 55) + rotas["tipo_destino"].map(franquia_descarga)
rotas["prazo_horas"] = np.ceil(prazo * 1.08).astype(int)
R = rotas.set_index("cod_rota")

# ---------------------------------------------------------------------------
# Veículos
# ---------------------------------------------------------------------------
N_VEICULOS = 56
letras = list("ABCDEFGHJKLMNPRSTUVWXYZ")
veiculos = pd.DataFrame({"cod_veiculo": [f"C{i:03d}" for i in range(1, N_VEICULOS + 1)]})
veiculos["placa"] = [
    "".join(rng.choice(letras, 3)) + str(rng.integers(10)) + rng.choice(list("ABCDEFGHIJ")) + f"{rng.integers(100):02d}"
    for _ in range(N_VEICULOS)
]
veiculos["tipo"] = rng.choice(["Carreta LS 6 eixos", "Bitrem 7 eixos", "Rodotrem 9 eixos"], N_VEICULOS, p=[0.30, 0.45, 0.25])
veiculos["capacidade_t"] = veiculos["tipo"].map({"Carreta LS 6 eixos": 32, "Bitrem 7 eixos": 38, "Rodotrem 9 eixos": 49})
veiculos["ano_fabricacao"] = rng.choice(np.arange(2008, 2024), N_VEICULOS, p=np.r_[[0.06] * 5, [0.055] * 5, [0.0708333333] * 6])
kml_tipo = {"Carreta LS 6 eixos": 2.45, "Bitrem 7 eixos": 2.20, "Rodotrem 9 eixos": 1.85}

# ---------------------------------------------------------------------------
# Motoristas
# ---------------------------------------------------------------------------
nomes = """Adair Gonçalves|Ademir Rocha|Adriano Pacheco|Ailton Barbosa|Alcides Moreira|Aline Siqueira|Altair Nogueira|
Amarildo Teixeira|Anderson Freitas|Antônio Queiroz|Aparecido Duarte|Benedito Falcão|Bruno Machado|Celso Arantes|
Cícero Bastos|Claudinei Moura|Cleber Assunção|Daniel Peixoto|Darci Furtado|Divino Cardoso|Edilson Prado|Edmar Vilela|
Elias Camargo|Elton Guimarães|Eurípedes Lacerda|Everaldo Pinto|Fábio Quintino|Flávio Sampaio|Geovane Maciel|
Gilberto Naves|Gilmar Resende|Hélio Barreto|Iraci Mendonça|Ivan Sardinha|Jair Coutinho|João Batista Leão|Joel Tavares|
José Carlos Brandão|Josiane Meireles|Juarez Fontes|Leandro Paiva|Lindomar Cunha|Luiz Fernando Porto|Marcelo Dantas|
Márcio Toledo|Mauro Bittencourt|Messias Andrade|Nelson Goulart|Nilton Caetano|Osmar Vidal|Paulo Sérgio Lemos|
Reginaldo Amorim|Renato Godoi|Roberto Salgado|Rogério Pimenta|Sandra Bueno|Sebastião Neves|Valdir Messias|Valter Rangel|
Wagner Leite|Wilson Pontes|Zenildo Braga""".replace("\n", "").split("|")
N_MOT = len(nomes)
motoristas = pd.DataFrame({"cod_motorista": [f"M{i:03d}" for i in range(1, N_MOT + 1)], "nome_motorista": nomes})
dias_adm = rng.integers(0, (pd.Timestamp("2023-10-01") - pd.Timestamp("2010-02-01")).days, N_MOT)
motoristas["data_admissao"] = pd.Timestamp("2010-02-01") + pd.to_timedelta(dias_adm, "D")
# Os 6 últimos da lista entraram durante o período, no lugar de quem saiu
for i in range(6):
    motoristas.loc[N_VEICULOS + i, "data_admissao"] = pd.Timestamp("2024-09-02") + pd.Timedelta(days=45 * i)
motoristas["vinculo"] = np.where(rng.random(N_MOT) < 0.70, "Frota própria", "Agregado")

# Horas a mais por 500 km que cada motorista leva na estrada. Quase todos ficam perto de zero.
ritmo = rng.normal(0, 0.35, N_MOT)
LENTOS = [13, 29, 44]
ritmo[LENTOS] = [3.4, 2.9, 3.8]

# Os mais antigos ficam com as rotas de porto: é isso que distorce o ranking bruto de atrasos
antiguidade = motoristas["data_admissao"].rank().to_numpy() / N_MOT
peso_porto = np.where(antiguidade <= 0.30, 5.0, 0.45)
peso_porto[LENTOS] = [0.25, 0.4, 0.2]

# ---------------------------------------------------------------------------
# Clientes e clima
# ---------------------------------------------------------------------------
clientes = pd.DataFrame(
    [
        ["K01", "Grãos do Sudoeste Comercial", "507318420001", "Rio Verde", "Trading"],
        ["K02", "Cooperativa dos Produtores do Rio Claro", "612094730001", "Jataí", "Cooperativa"],
        ["K03", "Serra Dourada Exportadora", "389516270001", "Goiânia", "Trading"],
        ["K04", "Óleos Paranaíba Indústria", "274830160001", "Itumbiara", "Indústria"],
        ["K05", "Rações Boa Pastagem", "458062910001", "Anápolis", "Indústria"],
        ["K06", "Armazéns Gerais Montividiu", "530971480001", "Montividiu", "Armazenagem"],
        ["K07", "Fazendas Reunidas Santa Luzia", "196420580001", "Mineiros", "Produtor rural"],
        ["K08", "Agrícola Três Barras", "721583090001", "Caiapônia", "Produtor rural"],
    ],
    columns=["cod_cliente", "nome_cliente", "cnpj", "cidade", "segmento"],
)
clientes["cnpj"] = clientes["cnpj"].map(cnpj_valido)
peso_cliente = {
    "Porto": [0.42, 0.18, 0.40, 0, 0, 0, 0, 0], "Terminal hidroviário": [0.4, 0.2, 0.3, 0, 0, 0, 0.1, 0],
    "Terminal ferroviário": [0.35, 0.2, 0.3, 0, 0, 0, 0.15, 0], "Indústria": [0, 0.1, 0, 0.5, 0.4, 0, 0, 0],
    "Armazém": [0, 0.15, 0, 0, 0, 0.4, 0.15, 0.3],
}
dias = pd.date_range("2024-01-01", "2025-12-31")
prob_chuva = {1: .58, 2: .55, 3: .50, 4: .25, 5: .08, 6: .03, 7: .02, 8: .03, 9: .12, 10: .35, 11: .52, 12: .60}
choveu = rng.random(len(dias)) < dias.month.map(prob_chuva).to_numpy()
clima = pd.DataFrame({"data": dias, "chuva_mm": np.where(choveu, np.round(rng.gamma(1.3, 11, len(dias)) + 0.4, 1), 0.0)})
CHUVA = dict(zip(clima["data"], clima["chuva_mm"]))


# ---------------------------------------------------------------------------
# Viagens
# ---------------------------------------------------------------------------
def preco_diesel(data):
    """Preço médio pago por litro, com alta suave ao longo dos dois anos."""
    return 5.92 + 0.36 * (data - INICIO).days / 730


def fila_descarga(tipo, data):
    """Horas médias de espera e descarga no destino."""
    pico, ano25 = data.month in PICO, data.year == 2025
    if tipo == "Porto":
        return (21.0 if ano25 else 16.0) if pico else 9.0
    if tipo.startswith("Terminal"):
        return (6.6 if ano25 else 5.4) if pico else 3.4
    return {"Indústria": 3.0, "Armazém": 2.2}[tipo] * (1.15 if pico else 1.0)


def produto_da_viagem(tipo, mes):
    if tipo == "Indústria":
        return rng.choice(["Soja", "Milho", "Farelo de soja"], p=[0.40, 0.35, 0.25])
    if mes in (1, 2, 3, 4, 5):
        return rng.choice(["Soja", "Milho"], p=[0.92, 0.08])
    if mes in (6, 7, 8, 9):
        return rng.choice(["Soja", "Milho"], p=[0.15, 0.85])
    return rng.choice(["Soja", "Milho"], p=[0.45, 0.55])


trocas = {int(v): (pd.Timestamp("2024-09-02") + pd.Timedelta(days=45 * i), N_VEICULOS + i)
          for i, v in enumerate(rng.choice([x for x in range(N_VEICULOS) if x not in LENTOS], 6, replace=False))}
linhas = []
for v in range(N_VEICULOS):
    vei = veiculos.loc[v]
    livre = INICIO + pd.Timedelta(hours=float(rng.uniform(4, 60)))
    while livre <= FIM:
        m = v if v not in trocas or livre < trocas[v][0] else trocas[v][1]
        pico = livre.month in PICO
        # Parada entre viagens: curta no pico, longa na entressafra
        livre += pd.Timedelta(hours=float(rng.exponential(5 if pico else 26)))
        # O carregamento é marcado entre 5h e 18h; no pico há mais encaixes à tarde
        faixa = rng.choice(["manha", "tarde"], p=[0.60, 0.40] if pico else [0.76, 0.24])
        hora = int(rng.integers(5, 13)) if faixa == "manha" else int(rng.integers(13, 19))
        prog = livre.normalize() + pd.Timedelta(hours=hora, minutes=int(rng.choice([0, 30])))
        if prog < livre:
            prog += pd.Timedelta(days=1)
        if prog > FIM - pd.Timedelta(days=1):
            break
        pico = prog.month in PICO
        pesos = []
        for tipo in R["tipo_destino"]:
            base = {"Porto": 1.0 * peso_porto[m], "Terminal hidroviário": 1.2, "Terminal ferroviário": 1.0,
                    "Indústria": 1.0, "Armazém": 1.1}[tipo]
            pesos.append(base * (1.35 if pico and tipo in ("Porto", "Armazém") else 1.0))
        pesos = np.array(pesos) / sum(pesos)
        cod_rota = rng.choice(R.index, p=pesos)
        rota = R.loc[cod_rota]
        km, tipo = rota["distancia_km"], rota["tipo_destino"]
        chuva = CHUVA[prog.normalize()]
        idade = prog.year - vei["ano_fabricacao"]

        # 1. Espera e carregamento na origem: não se carrega grão com chuva
        carga = rng.gamma(4, 0.60 if not pico else 0.78) + min(chuva, 40) * 0.075 * rng.uniform(0.5, 1.5)
        # 2. Estrada
        velocidade = rng.normal(59, 2.2)
        transito = horas_de_estrada(km, velocidade) + ritmo[m] * km / 500 + rng.gamma(2, 0.25)
        transito += rota["km_nao_pavimentado"] * (0.012 + 0.0012 * min(chuva, 40))
        quebra = rng.random() < (0.006 + 0.0028 * max(idade - 6, 0)) * (0.5 + km / 600)
        if quebra:
            transito += rng.uniform(6, 22)
        transito = max(transito, km / 75)
        saida = prog + pd.Timedelta(hours=float(carga))
        chegada = saida + pd.Timedelta(hours=float(transito))
        # 3. Fila e descarga no destino
        media = fila_descarga(tipo, prog)
        descarga = rng.gamma(3.2, media / 3.2)
        # Destinos que não são porto recebem das 6h às 19h: quem chega à noite espera abrir
        if tipo != "Porto":
            h = chegada.hour + chegada.minute / 60
            if h >= 19 or h < 6:
                descarga += (30 - h) % 24 if rng.random() < 0.45 else 0
        descarga = max(descarga, 0.7)
        entrega = chegada + pd.Timedelta(hours=float(descarga))

        # Retorno: parte dos caminhões volta de porto com fertilizante de outro contrato
        if tipo == "Porto":
            km_vazio = km * (rng.uniform(0.10, 0.30) if rng.random() < 0.72 else rng.uniform(0.9, 1.0))
            volta = horas_de_estrada(km, 62) + 6
        else:
            km_vazio = km * rng.uniform(0.55, 1.0)
            volta = horas_de_estrada(km_vazio, 62) + 1
        km_total = km * rng.uniform(1.0, 1.04) + km_vazio
        peso = vei["capacidade_t"] * rng.uniform(0.93, 1.0)
        kml = kml_tipo[vei["tipo"]] * (1 - 0.012 * max(idade - 4, 0)) * rng.normal(1, 0.03)
        litros = km_total / (kml * (1 + 0.22 * km_vazio / km_total))
        ciclo = (entrega - prog).total_seconds() / 3600 + km_vazio / 62
        frete = peso * (19 + 0.268 * km) * (1.12 if pico else 1.0) * (1.035 if prog.year == 2025 else 1.0)
        atraso = (entrega - prog).total_seconds() / 3600 - rota["prazo_horas"]
        # Contrato: multa de 2% do frete a cada 6 horas iniciadas de atraso, com teto de 10%
        multa = frete * min(0.02 * np.ceil(atraso / 6), 0.10) if atraso > 0 else 0.0
        linhas.append({
            "id_viagem": 0, "cod_rota": cod_rota, "cod_motorista": motoristas.loc[m, "cod_motorista"],
            "cod_veiculo": vei["cod_veiculo"], "cod_cliente": rng.choice(clientes["cod_cliente"], p=peso_cliente[tipo]),
            "produto": produto_da_viagem(tipo, prog.month), "peso_t": round(peso, 2),
            "carregamento_programado": prog, "saida_origem": saida, "chegada_destino": chegada, "entrega_concluida": entrega,
            "km_rodado": round(km_total), "km_vazio": round(km_vazio), "litros_diesel": round(litros, 1),
            "custo_diesel": round(litros * preco_diesel(prog) * rng.normal(1, 0.012), 2),
            "custo_pedagio": round(rota["pedagio_viagem"] * (1.04 if prog.year == 2025 else 1) * rng.choice([0.9, 1.0, 1.1]), 2),
            "custo_manutencao": round(km_total * (0.62 + 0.035 * max(idade - 4, 0)) + (rng.uniform(900, 4200) if quebra else 0), 2),
            "custo_fixo": round(ciclo * CUSTO_FIXO_HORA, 2), "valor_frete": round(frete, 2), "multa_atraso": round(multa, 2),
            "status": "Concluída",
        })
        livre = entrega + pd.Timedelta(hours=float(volta))

v = pd.DataFrame(linhas).sort_values(["carregamento_programado", "cod_veiculo"]).reset_index(drop=True)
v["id_viagem"] = np.arange(60001, 60001 + len(v))
momentos = ["carregamento_programado", "saida_origem", "chegada_destino", "entrega_concluida"]
for c in momentos:
    v[c] = v[c].dt.round("min")

# ---------------------------------------------------------------------------
# Problemas de qualidade, como em uma exportação real
# ---------------------------------------------------------------------------
n = len(v)
sorteio = rng.permutation(n)
canceladas, sem_entrega, sem_mot, km_x10, peso_kg, invertidas, formato_br = np.split(
    sorteio[: 170 + 60 + 210 + 18 + 140 + 25 + 2600], np.cumsum([170, 60, 210, 18, 140, 25]))
em_transito = v.index[v["entrega_concluida"] > FIM]
financeiro = ["litros_diesel", "custo_diesel", "custo_pedagio", "custo_manutencao", "custo_fixo", "valor_frete", "multa_atraso"]

v.loc[invertidas, ["chegada_destino", "saida_origem"]] = v.loc[invertidas, ["saida_origem", "chegada_destino"]].to_numpy()
t = v.astype(object)
for c in momentos:
    iso = v[c].dt.strftime("%Y-%m-%d %H:%M")
    t[c] = iso
    t.loc[formato_br, c] = v.loc[formato_br, c].dt.strftime("%d/%m/%Y %H:%M")
t.loc[canceladas, "status"] = "Cancelada"
t.loc[canceladas, momentos[1:] + financeiro + ["km_rodado", "km_vazio"]] = None
t.loc[sem_entrega, "entrega_concluida"] = None
t.loc[em_transito, ["entrega_concluida", "multa_atraso"]] = None
t.loc[em_transito.difference(canceladas), "status"] = "Em trânsito"
t.loc[sem_mot, "cod_motorista"] = None
t.loc[km_x10, "km_rodado"] = v.loc[km_x10, "km_rodado"] * 10
t.loc[peso_kg, "peso_t"] = (v.loc[peso_kg, "peso_t"] * 1000).round()
t = pd.concat([t, t.iloc[rng.choice(n, 130, replace=False)]]).sort_values("id_viagem", kind="stable")
t[["peso_t", "km_rodado", "km_vazio"] + financeiro] = t[["peso_t", "km_rodado", "km_vazio"] + financeiro].astype(float)
t[["km_rodado", "km_vazio"]] = t[["km_rodado", "km_vazio"]].astype("Int64")

rotas.loc[rotas["cod_rota"].isin(["R04", "R05"]), "destino"] = "Sao Simao"
motoristas["data_admissao"] = motoristas["data_admissao"].dt.strftime("%Y-%m-%d")
motoristas.loc[[4, 17, 38], "nome_motorista"] = motoristas.loc[[4, 17, 38], "nome_motorista"].str.upper()
motoristas.loc[[9, 25], "nome_motorista"] = motoristas.loc[[9, 25], "nome_motorista"] + "  "
motoristas.loc[motoristas.index[motoristas["vinculo"] == "Agregado"][:5], "vinculo"] = "AGREGADO"
veiculos.loc[[3, 20, 41], "placa"] = veiculos.loc[[3, 20, 41], "placa"].map(lambda p: f"{p[:3]}-{p[3:]}".lower())
clima["data"] = clima["data"].dt.strftime("%Y-%m-%d")

for nome, tabela in {"viagens": t, "rotas": rotas, "motoristas": motoristas, "veiculos": veiculos,
                     "clientes": clientes, "clima": clima}.items():
    tabela.to_csv(PASTA_SAIDA / f"{nome}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"{nome}.csv: {len(tabela):,} linhas")
