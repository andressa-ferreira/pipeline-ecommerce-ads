# Análises

Gerado por `python -m src.analises`.

## 01_logistica_atraso_por_uf

Logística: quais estados têm mais atraso na entrega? Só estados com pelo menos 500 pedidos entregues, para não tirar conclusão de amostra pequena.

| uf | pedidos_entregues | pct_no_prazo | prazo_prometido_medio_dias | entrega_real_media_dias | nota_media |
|---|---|---|---|---|---|
| MA | 717 | 82.6 | 31.1 | 21.5 | 3.83 |
| CE | 1279 | 86.2 | 32.0 | 21.2 | 3.94 |
| BA | 3256 | 87.8 | 30.1 | 19.3 | 3.93 |
| RJ | 12353 | 87.9 | 27.0 | 15.2 | 3.96 |
| PA | 946 | 88.8 | 37.8 | 23.7 | 3.91 |
| ES | 1995 | 89.3 | 26.2 | 15.7 | 4.08 |
| PB | 517 | 89.6 | 33.6 | 20.4 | 4.08 |
| MS | 701 | 90.3 | 26.6 | 15.5 | 4.16 |
| PE | 1593 | 90.4 | 31.7 | 18.4 | 4.08 |
| SC | 3547 | 91.8 | 26.4 | 14.9 | 4.13 |

## 02_logistica_atraso_e_nota

Logística: quanto o atraso pesa na avaliação do cliente? "1 a 3 dias" quer dizer entregue de 1 a 3 dias depois do prazo prometido.

| situacao | pedidos | nota_media | pct_notas_1_ou_2 |
|---|---|---|---|
| 1. no prazo | 89448 | 4.29 | 9.2 |
| 2. 1 a 3 dias de atraso | 1852 | 3.29 | 32.2 |
| 3. 4 a 7 dias de atraso | 1748 | 2.11 | 67.6 |
| 4. mais de 7 dias de atraso | 2782 | 1.7 | 79.2 |

## 03_logistica_chuva

Logística: em dia de chuva a entrega atrasa mais? Só as 10 cidades com clima. Chuva vem de reanálise (ERA5), não de pluviômetro, e o dia da entrega é o dia em que o pedido chegou: serve para ver associação, não causa.

| dia_da_entrega | pedidos | pct_no_prazo | nota_media |
|---|---|---|---|
| dia com chuva (>= 10 mm) | 3019 | 92.0 | 4.1 |
| sem chuva relevante | 30877 | 93.5 | 4.16 |

## 04_ecommerce_categorias

E-commerce: quais categorias geram mais receita?

| categoria | pedidos | receita | preco_medio_item | frete_pct_da_receita |
|---|---|---|---|---|
| health_beauty | 8836 | 1258681 | 130.2 | 14.5 |
| watches_gifts | 5624 | 1205006 | 201.1 | 8.3 |
| bed_bath_table | 9417 | 1036989 | 93.3 | 19.7 |
| sports_leisure | 7720 | 988049 | 114.3 | 17.1 |
| computers_accessories | 6689 | 911954 | 116.5 | 16.2 |
| furniture_decor | 6449 | 729762 | 87.6 | 23.7 |
| cool_stuff | 3632 | 635291 | 167.4 | 13.2 |
| housewares | 5884 | 632249 | 90.8 | 23.1 |
| auto | 3897 | 592720 | 140 | 15.6 |
| garden_tools | 3518 | 485256 | 111.6 | 20.4 |

## 05_ecommerce_vendas_por_mes

E-commerce: como as vendas evoluem mês a mês?

| mes | pedidos | receita | ticket_medio |
|---|---|---|---|
| 2016-09 | 4 | 267 | 66.8 |
| 2016-10 | 324 | 49508 | 152.8 |
| 2016-12 | 1 | 11 | 10.9 |
| 2017-01 | 800 | 120313 | 150.4 |
| 2017-02 | 1780 | 247303 | 138.9 |
| 2017-03 | 2682 | 374344 | 139.6 |
| 2017-04 | 2404 | 359927 | 149.7 |
| 2017-05 | 3700 | 506071 | 136.8 |
| 2017-06 | 3245 | 433039 | 133.4 |
| 2017-07 | 4026 | 498031 | 123.7 |
| 2017-08 | 4331 | 573972 | 132.5 |
| 2017-09 | 4285 | 624402 | 145.7 |
| 2017-10 | 4631 | 664219 | 143.4 |
| 2017-11 | 7544 | 1010271 | 133.9 |
| 2017-12 | 5673 | 743914 | 131.1 |
| 2018-01 | 7269 | 950030 | 130.7 |
| 2018-02 | 6728 | 844179 | 125.5 |
| 2018-03 | 7211 | 983213 | 136.3 |
| 2018-04 | 6939 | 996648 | 143.6 |
| 2018-05 | 6873 | 996518 | 145 |
| 2018-06 | 6167 | 865124 | 140.3 |
| 2018-07 | 6292 | 895507 | 142.3 |
| 2018-08 | 6512 | 854686 | 131.2 |
| 2018-09 | 16 | 145 | 9.1 |
| 2018-10 | 4 | – | – |

## 06_marketing_campanhas

Marketing: qual campanha entrega mais retorno por real investido? Razões calculadas sobre os totais (soma de cliques / soma de impressões), não média de médias diárias.

| plataforma | campanha | custo | cliques | ctr_pct | cpc | cpa | roas |
|---|---|---|---|---|---|---|---|
| google | Pesquisa | Marca | 148403.0 | 165005 | 11.96 | 0.9 | 15.17 | 9.03 |
| meta | Remarketing | Carrinho | 161941.0 | 248206 | 2.2 | 0.65 | 20.24 | 6.76 |
| google | Display | Remarketing | 125131.0 | 276883 | 0.6 | 0.45 | 24.33 | 5.68 |
| google | Shopping | Catálogo | 299413.0 | 425520 | 1.2 | 0.7 | 25.3 | 5.43 |
| meta | Catálogo | Dinâmico | 224953.0 | 298813 | 1.6 | 0.75 | 38.02 | 3.62 |
| google | Pesquisa | Genérico | 435428.0 | 270747 | 3.5 | 1.61 | 72.41 | 1.87 |
| meta | Prospecção | Interesses | 442664.0 | 551750 | 1.1 | 0.8 | 90.56 | 1.53 |
| meta | Vídeo | Reconhecimento | 893805.0 | 995096 | 0.35 | 0.9 | 298.23 | 0.46 |

## 07_marketing_negocio_inteiro

Marketing: o investimento compensa olhando o negócio todo, não só o que o anúncio atribui a si? CAC e ROAS "blended" dividem pelo total de pedidos e de receita do trimestre. Os anúncios são simulados, então o valor está no método, não nos números.

| trimestre | pedidos | receita | custo_anuncios | cac_blended | roas_blended | pct_pedidos_dos_anuncios |
|---|---|---|---|---|---|---|
| 2016-T3 | 4 | 267 | 104.0 | 25.97 | 2.57 | 75.0 |
| 2016-T4 | 325 | 49519 | 9229.0 | 28.4 | 5.37 | 53.8 |
| 2017-T1 | 5262 | 741960 | 145259.0 | 27.61 | 5.11 | 54.4 |
| 2017-T2 | 9349 | 1299037 | 256005.0 | 27.38 | 5.07 | 55.7 |
| 2017-T3 | 12642 | 1696405 | 349163.0 | 27.62 | 4.86 | 54.5 |
| 2017-T4 | 17848 | 2418405 | 490347.0 | 27.47 | 4.93 | 54.6 |
| 2018-T1 | 21208 | 2777423 | 580889.0 | 27.39 | 4.78 | 54.5 |
| 2018-T2 | 19979 | 2858290 | 547680.0 | 27.41 | 5.22 | 55.4 |
| 2018-T3 | 12820 | 1750339 | 352954.0 | 27.53 | 4.96 | 55.2 |
| 2018-T4 | 4 | – | 109.0 | 27.26 | – | 0.0 |
