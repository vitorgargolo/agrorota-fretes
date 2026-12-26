# SLA, atrasos e custo de frete no agro

**Os atrasos custaram R$ 868 mil em 2025, 35% a mais que em 2024. Esta análise mostra que o problema está na fila dos portos durante a safra, e não na estrada nem na maioria dos motoristas.**

Análise de dois anos de viagens da AgroRota Transportes, uma transportadora fictícia de grãos de Rio Verde (GO): 16,8 mil viagens, 14 rotas, 56 caminhões e 62 motoristas. Empresa, pessoas e dados são fictícios. As distâncias são aproximadas.

![Prévia da página Visão executiva do painel](imagens/painel-1-visao-executiva.png)

## O problema

A diretoria sabe que os atrasos na safra custam caro, mas não sabe onde agir. As perguntas foram:

1. O cumprimento do prazo (SLA) está melhorando ou piorando, e quanto o atraso custa?
2. Quais rotas e períodos estouram o prazo?
3. O tempo é perdido na origem, na estrada ou no destino?
4. Quais motoristas atrasam mais do que o esperado para as viagens que fazem?
5. O que encarece o quilômetro rodado?

## O que os dados mostram

| Indicador | 2024 | 2025 |
| --- | ---: | ---: |
| Entregas no prazo (SLA) | 82,1% | 80,5% |
| Custo do atraso (multas e caminhão parado) | R$ 642 mil | R$ 868 mil |
| SLA dos portos na safra | 67,9% | 52,2% |
| Horas de fila e descarga nos portos na safra | 16,0 h | 20,8 h |
| Custo por km rodado | R$ 6,12 | R$ 6,32 |

- **O prejuízo está concentrado.** As três rotas de porto fazem 19% das viagens e 59% do custo do atraso em 2025.
- **O tempo é perdido na fila, não na estrada.** Na safra, a descarga no porto demora 9,4 horas a mais que na entressafra. O tempo de estrada fica praticamente igual.
- **O ranking bruto de motoristas engana.** Dos 10 com maior atraso médio, 9 concentram viagens para porto e nenhum passa do esperado com segurança estatística. Os 3 que passam estão entre a 12ª e a 15ª posição.
- **Carregar rota curta à tarde atrasa.** Até 250 km, o SLA cai de 91,1% para 65,2% quando o carregamento é marcado a partir das 13h, porque o caminhão chega com o destino fechado.
- **Caminhão com mais de 10 anos custa de 12% a 14% mais por km** que um mais novo do mesmo tipo, por diesel e manutenção.

![Entregas no prazo por mês, portos e demais destinos](imagens/01-sla-porto-safra.png)

![Horas a mais na safra, por etapa da viagem](imagens/02-onde-o-tempo-aumenta.png)

![Atraso médio e horas acima do esperado por motorista](imagens/03-motoristas.png)

![SLA por distância e turno de carregamento](imagens/04-turno-carregamento.png)

## O painel

São 4 páginas com a mesma identidade, inspirada na estrada: marrom de terra no fundo dos destaques e laranja de sinalização para o que pede atenção.

| Rotas e safra | Motoristas |
| --- | --- |
| ![Prévia da página Rotas e safra](imagens/painel-2-rotas-e-safra.png) | ![Prévia da página Motoristas](imagens/painel-3-motoristas.png) |

![Prévia da página Custo e programação](imagens/painel-4-custo-e-programacao.png)

As imagens do painel são prévias do layout, montadas com os números deste projeto. Não são capturas do Power BI Desktop, onde fontes, cores das barras e espaçamentos podem variar um pouco.

## Recomendações

| Ação | Efeito estimado sobre 2025, com o mesmo volume |
| --- | --- |
| Negociar janelas de descarga nos portos antes da safra, para voltar à fila de 2024 | R$ 226 mil |
| Marcar pela manhã o carregamento das rotas de até 250 km | R$ 83 mil |
| Conversar com os 3 motoristas acima do esperado e entender a causa | R$ 48 mil |

Os valores são simulações simples e não devem ser somados. As contas estão em [`docs/numeros_de_conferencia.md`](docs/numeros_de_conferencia.md).

**Estadia a apurar.** A lei prevê [5 horas para carga e descarga](https://www.gov.br/antt/pt-br/assuntos/cargas/carga-descarga), contadas da chegada ao destino. Depois disso, é devido um valor por tonelada e por hora. Nos portos, o tempo excedente de 2025 equivale a até R$ 1,45 milhão. É um teto teórico: a cobrança depende do contrato e da prova do horário de chegada, e precisa de avaliação jurídica.

## Como o projeto foi feito

1. **Limpeza (Power Query e Python):** 130 linhas duplicadas, datas em dois formatos, 25 viagens com saída e chegada trocadas, 140 pesos em quilos, 18 quilometragens com um zero a mais e 210 viagens sem motorista.
2. **Consultas (SQL):** 8 perguntas de negócio em SQLite, com CTE, `LAG`, `RANK`, `FIRST_VALUE`, média móvel e soma acumulada em funções de janela.
3. **Estatística (Python):** correlação e regressão linear múltipla do desvio de prazo, com teste em viagens que o modelo não viu.
4. **Modelo e painel (Power BI):** esquema estrela com 1 tabela fato e 5 dimensões, 46 medidas DAX (36 de análise e 10 de apoio visual) e 4 páginas.

Uso IA como apoio para trazer eficiência, conferência e automatização para as minhas atividades na construção do código e do painel.

### Definições

- **SLA:** entrega concluída em até o prazo contratado da rota, contado do horário marcado para carregar. Viagens canceladas, em trânsito ou sem hora de entrega ficam fora do cálculo.
- **Custo do atraso:** multa contratual mais R$ 55 de custo fixo por hora de atraso.
- **Safra:** meses de escoamento, de fevereiro a abril (soja) e julho e agosto (milho).
- **Horas acima do esperado:** no painel e no SQL, a comparação é com a média da mesma rota, período e ano. Na regressão, também entram chuva, horário e idade do caminhão. Os valores mudam um pouco, e o teste estatístico vem da regressão.

### Limites

A regressão explica 25% da variação do prazo (R² de 0,25). O resto depende de fatores que a base não tem, como a fila de cada terminal no dia. Os efeitos são associações, e não prova de causa. Resultados completos em [`docs/resultados_regressao.md`](docs/resultados_regressao.md).

## Estrutura

```text
dados/brutos/    6 CSVs como saíram do sistema, com os problemas de qualidade
dados/           banco SQLite já tratado
sql/             8 consultas, uma por pergunta de negócio
scripts/         geração da base, limpeza, regressão, gráficos, identidade visual e conferência
powerbi/         projeto do Power BI (.pbip), com modelo e relatório em texto
docs/            resultados da regressão e números de conferência
imagens/         gráficos e prévias do painel usados neste README
```

## Como abrir o painel

1. Instale a versão atual do [Power BI Desktop](https://www.microsoft.com/pt-br/power-platform/products/power-bi/desktop).
2. Baixe o repositório em **Code > Download ZIP** e extraia em uma pasta de caminho curto, como `C:\Projetos`.
3. Abra `powerbi/AgroRota.pbip`. O painel abre sem dados: clique em **Atualizar** para carregar.
4. Se o Power BI pedir credenciais, escolha **Anônimo**. Se pedir o nível de privacidade, escolha **Público**.
5. Use **Arquivo > Salvar como** para gerar um `.pbix`, que já guarda os dados.

Os dados vêm deste repositório. Para usar os arquivos do computador, troque o parâmetro `FonteDados` pelo caminho da pasta `dados\brutos\`, com a barra no final.

## Como reproduzir

```bash
pip install -r requirements.txt
python scripts/gerar_dados.py
python scripts/montar_sqlite.py
python scripts/analise_atrasos.py
python scripts/conferir_numeros.py
python scripts/gerar_graficos.py
```

## Autor

Vitor Argolo, em transição da área administrativa para análise de dados. [GitHub](https://github.com/VitorArgolo-BI)
