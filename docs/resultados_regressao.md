# Resultados da correlação e da regressão

Base: 16.520 viagens avaliadas no SLA. Gerado por `scripts/analise_atrasos.py`.

## Correlação com o desvio de prazo

Coeficiente de Pearson: de -1 a 1, e perto de zero quando não há relação linear.

| Variável | Todas as viagens | Só portos |
| --- | ---: | ---: |
| Horas na descarga | 0,62 | 0,85 |
| Horas no carregamento | 0,33 | 0,22 |
| Horas na estrada | -0,05 | 0,23 |
| Viagem na safra | 0,29 | 0,44 |
| Carregamento à tarde | 0,15 | 0,09 |
| Chuva no dia (mm) | 0,12 | 0,03 |
| Idade do caminhão | 0,03 | 0,04 |
| Distância da rota | -0,14 | -0,03 |

## Regressão linear múltipla

Efeito de cada fator em horas, com os demais mantidos iguais. Cada rota tem seu próprio nível de partida.

| Fator | Efeito (h) | Intervalo de 95% | Valor p |
| --- | ---: | ---: | ---: |
| Safra, em destinos que não são porto | 2,03 | 1,89 a 2,16 | < 0,001 |
| Adicional de porto na safra | 5,48 | 4,72 a 6,24 | < 0,001 |
| Adicional de porto na safra, só em 2025 | 4,99 | 3,99 a 5,99 | < 0,001 |
| Carregamento a partir das 13h, rotas acima de 250 km | 0,31 | -0,03 a 0,65 | 0,071 |
| Adicional do carregamento à tarde em rotas de até 250 km | 2,11 | 1,71 a 2,51 | < 0,001 |
| Cada 10 mm de chuva no dia do carregamento | 0,99 | 0,89 a 1,09 | < 0,001 |
| Cada ano de idade do caminhão | 0,05 | 0,01 a 0,08 | 0,006 |

- R²: 0,25. O modelo explica essa parte da variação. O restante vem de fatores que a base não tem.
- Erro médio em viagens não vistas: 4,0 h, contra 4,4 h de quem usa só a média da rota.
- Os efeitos são associações estimadas em dados históricos, e não prova de causa.

## Motoristas acima do esperado

Horas por viagem que o modelo não explica. A lista só traz quem fica acima de zero mesmo no limite inferior do intervalo.

| Motorista | Viagens | % em porto | Posição no ranking bruto | Horas acima do esperado | Intervalo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Celso Arantes | 328 | 7,6 | 12 | 2,26 | 1,30 a 3,21 |
| Márcio Toledo | 341 | 5,3 | 13 | 1,73 | 0,84 a 2,63 |
| Gilberto Naves | 325 | 9,8 | 15 | 1,34 | 0,37 a 2,30 |

Dos 10 motoristas com maior atraso médio bruto, 9 fazem mais de 40% das viagens para porto e 0 fica(m) de fato acima do esperado.
