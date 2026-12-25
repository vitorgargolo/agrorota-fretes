# Números de conferência

Calculados em SQL sobre `dados/agrorota.db`, só com viagens avaliadas no SLA. Compare com as medidas do Power BI, usando os mesmos filtros.

## Total por ano

| Ano | Viagens | SLA % | Horas de Atraso | Custo do Atraso (R$) | Multas (R$) | Custo por Km (R$) | Horas na Descarga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024 | 8.267 | 82,1 | 7.238 | 641.615 | 243.520 | 6,12 | 6,3 |
| 2025 | 8.253 | 80,5 | 9.407 | 868.188 | 350.808 | 6,32 | 6,9 |

## Tipo de destino em 2025

| Tipo de destino | Viagens | SLA % | Horas de Atraso | Custo do Atraso (R$) | Multas (R$) | Custo por Km (R$) | Horas na Descarga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Armazém | 2.080 | 84,5 | 1.372 | 92.762 | 17.287 | 6,75 | 3,6 |
| Indústria | 2.121 | 83,5 | 1.329 | 106.242 | 33.147 | 5,67 | 4,8 |
| Porto | 1.594 | 72,6 | 4.642 | 512.956 | 257.666 | 6,58 | 14,9 |
| Terminal ferroviário | 1.088 | 80,1 | 837 | 72.104 | 26.095 | 5,73 | 6,9 |
| Terminal hidroviário | 1.370 | 79,6 | 1.227 | 84.123 | 16.614 | 7,13 | 6,1 |

## Período em 2025

| Período | Viagens | SLA % | Horas de Atraso | Custo do Atraso (R$) | Multas (R$) | Custo por Km (R$) | Horas na Descarga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Entressafra | 4.250 | 89,0 | 1.742 | 145.451 | 49.662 | 6,11 | 5,1 |
| Safra de milho | 1.661 | 73,1 | 2.848 | 270.710 | 114.084 | 6,50 | 8,8 |
| Safra de soja | 2.342 | 70,5 | 4.818 | 452.027 | 187.063 | 6,56 | 8,9 |

## Rotas em 2025

| Rota | Viagens | SLA % | Horas de Atraso | Custo do Atraso (R$) | Multas (R$) | Custo por Km (R$) | Horas na Descarga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Caiapônia > Jataí | 707 | 84,3 | 482 | 34.121 | 7.631 | 6,06 | 3,5 |
| Jataí > Santos | 518 | 80,7 | 1.073 | 116.984 | 57.976 | 6,57 | 15,1 |
| Jataí > Uberlândia | 520 | 81,2 | 285 | 27.104 | 11.449 | 5,41 | 5,2 |
| Mineiros > Rondonópolis | 538 | 82,3 | 374 | 31.057 | 10.494 | 5,77 | 6,5 |
| Montividiu > Rio Verde | 680 | 86,2 | 431 | 27.107 | 3.419 | 9,34 | 3,4 |
| Paraúna > Rio Verde | 693 | 83,0 | 460 | 31.534 | 6.238 | 6,63 | 3,8 |
| Quirinópolis > São Simão | 664 | 79,8 | 512 | 33.856 | 5.674 | 8,39 | 5,9 |
| Rio Verde > Anápolis | 529 | 84,1 | 343 | 27.518 | 8.642 | 5,67 | 4,8 |
| Rio Verde > Araguari | 550 | 78,0 | 463 | 41.047 | 15.600 | 5,69 | 7,2 |
| Rio Verde > Itumbiara | 519 | 86,9 | 282 | 20.752 | 5.228 | 5,81 | 4,3 |
| Rio Verde > Paranaguá | 521 | 71,2 | 1.641 | 192.131 | 101.891 | 6,62 | 14,3 |
| Rio Verde > Santos | 555 | 66,3 | 1.928 | 203.841 | 97.800 | 6,55 | 15,2 |
| Rio Verde > São Simão | 706 | 79,5 | 715 | 50.267 | 10.940 | 6,56 | 6,3 |
| Santa Helena de Goiás > Goiânia | 553 | 81,7 | 419 | 30.868 | 7.827 | 6,07 | 4,9 |

## Portos na safra, por ano

| Ano | Viagens | SLA % | Horas de Atraso | Custo do Atraso (R$) | Multas (R$) | Custo por Km (R$) | Horas na Descarga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024 | 856 | 67,9 | 2.385 | 269.527 | 138.350 | 6,43 | 16,0 |
| 2025 | 795 | 52,2 | 4.330 | 476.002 | 237.867 | 6,79 | 20,8 |

## Estimativas das recomendações

| Recomendação | Conta | Valor (R$ por ano) |
| --- | --- | ---: |
| Fila dos portos na safra de volta ao nível de 2024 | 795 viagens x (R$ 598,74 - R$ 314,87) | 225.682 |
| Rotas de até 250 km carregadas pela manhã | 1.454 viagens x (R$ 89,41 - R$ 32,11) | 83.313 |
| 3 motoristas no ritmo dos demais | horas acima do esperado x viagens de 2025 x R$ 55 por hora | 47.881 |
