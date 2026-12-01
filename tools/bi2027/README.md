# BI 2027 — painel do RC (em desenho)

Protótipos com dados reais do Gabriel (e do Lucas no roteiro), dados de 19/11/2026. **Nada disto está publicado**: fica fora de `site/`.

## Telas aprovadas até agora
- `prototipos/inicio.html` — tela inicial (modelo 2, versão limpa)
  - Volume geral / Plano Performance em toneladas, checkpoints 80% · 100% · 105% com gap em t por checkpoint, ranking embutido.
  - KPIs com cor e sombra: Faturamento (verde, cifrão), Fórmula Natural (azul claro, logo), Origens (azul royal, logo), Pet Care (rosa — cor ainda a definir). FN e Origens em toneladas. Objetivo ao lado do %.
  - Positivação e Mix em barras verticais.
  - Barra inferior: Mês atual · Performance · Campanhas · Roteiro · Clientes.
  - Faturamento, FN, Origens e Pet Care por RC e os objetivos são **exemplo** (falta achar no BI por RC).
- `prototipos/mes_atual.html` — lista de clientes ativos: razão social, objetivo, faturado, carteira, gap, dias sem compra; filtros Todos / Faltam / Sem pedido / Batidos.
- `prototipos/roteiro.html` — roteiro sugerido de 4 semanas (Gabriel e Lucas).

## Regras decididas
- Objetivo por cliente (a partir de jan/2027): curva por tamanho de 5% (maior) a 40% (menor), calibrada para a soma = Plano Performance + 10% de folga; cliente novo = 150 kg; sem recuperação de gap por enquanto (rever após o 1º trimestre). Base final: média dos últimos 3 meses fechados (na prévia: média 2026).
- Roteiro: A semanal, B quinzenal, C mensal (curva de volume 80/15/5); mix em terços (flag "foco mix"); máximo 8 visitas/dia — se passar, o menor cliente do dia perde frequência; dia fixo por cliente, ordem pelo menor deslocamento (30 km/h + 10 min/parada). Tempo de visita só no cálculo (15 min a 3h), não aparece na tela. Todos presenciais. Sexta dos pequenos (C + menores B) para Maria, Yuri, Lucas e Thiago (pedido na quinta → entrega na terça). RCs são PJ: tom de "rota sugerida".

## Pendências
- Cor do Pet Care; KPIs por RC (Faturamento, FN, Origens, Pet Care) e objetivos de Positivação e Mix.
- Roteiro dos demais RCs: geocodificar os endereços (já extraídos do BI: Curva ABC, dims CÓD RC, CÓD CLIENTE, ENDEREÇO COMPLETO, CIDADE). 33 de 225 endereços ficaram aproximados (bairro/cidade).
- Dias que misturam cidades (ex.: Gabriel sexta S1) — avaliar separar por cidade.
- Mix do mês por cliente exige extração dos itens do mês (~3 min).

## Fontes
- `fontes/*.tpl.html` + `dados/*.json` geram os protótipos (`/*DATA*/` e `@@FN@@`/`@@OR@@` substituídos pelos dados e logos).
- `fontes/roteiro.py <pasta com rot_cli.json e geo.json>` gera `roteiro.json`.

## Regras definidas pelo Erick (24/11/2026) — base: tools/juridico/contrato_rc_resumo.md
- Nunca mencionar no BI a faixa abaixo de 80% do acelerador (redução de comissão). Simulação de comissão mostra só regular (80–100,99%) e as faixas de acelerador (≥ 101%).
- Roteiro e frequência são sempre "sugestão"; nada de controle de jornada, horário ou registro obrigatório de visitas (autonomia do RC PJ).
- Planejamento mensal = relatório de andamento dos negócios (cl. 1ª §3 / 12ª §3). Comunicar como diretriz com 30 dias de antecedência (cl. 2ª §4) antes de valer.
- Incentivo do planejamento: acesso à verba de negociação (para clientes, com autorização escrita caso a caso) e selo/ranking. Sem bônus em dinheiro ao RC por enquanto.
- Plano x realizado serve para acelerador e gestão; não usar a tela como instrumento de cobrança/notificação.
- Fotos dos RCs (tools/bi2027/fotos) só entram no BI com concordância de cada um (LGPD).
- Quando o planejamento gravar propostas/comissões: proteger os links com login (Cloudflare Access) antes de publicar.

## Itens por cliente (6 meses) — 1x por mês
- No 1º dia útil do mês: Curva ABC, `__filtroLista` com os 6 meses mais recentes (inclui o mês vigente), dims [CÓD CLIENTE, PRODUTO], medida PESO decrescente, `__itensBg()`; gravar `tools/itens6.json` = {extraido_em, meses, produtos, linhas:[[cli, idx, kg]]} e conferir a soma com o Total.
- Usado no Início (itens por cliente) e na Performance (mix médio e itens abandonados). Nos outros dias o arquivo é reaproveitado.
- Performance · Clientes em queda (Volume): "recuperar" = (média 2025 × 12 − realizado 2026 até hoje, com carteira) ÷ meses restantes do ano (inclui o vigente).
- Clientes sem compra: só "Sem compra há mais de 70 dias" e "Inativos no BI", cada um abre a lista com 1 toque.

## Prime com carteira (desde 01/12/2026)
- Atingimento do Prime = (faturado + peso não faturado) ÷ (objetivo do BI + 5%). O rebate continua apurado sobre o faturado.
- Objetivo total da rede: carteira de todas as famílias dos clientes da rede (inclusive as que não estão em nenhum grupo).
- Grupos G1/G2/G3: extração diária na Curva ABC, sem filtro MES/ANO: dims [CÓD CLIENTE, GRUPO REBATE], medida [PESO NÃO FATURADO] ordenada decrescente, `__itensBg()` → `carteira_grupo` = {cli: {G1, G2, G3, SEM}} no `__exportar` (o importador grava extrato/carteira_grupo.json). Total = PESO NÃO FATURADO do BI.
