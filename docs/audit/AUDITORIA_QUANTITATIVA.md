# Auditoria quantitativa do projeto (dezembro de 2026)

Escopo: motor de backtest, estratégias, ML, simulação e dados em Python; risco, execução, sinais, dados de mercado e
banco em Rust. As linhas citadas são do commit `3bdc592`, o estado do `main` antes da auditoria. "Medido" significa que o
defeito foi reproduzido com um experimento; "lido", que foi constatado no código. A última coluna cita o teste que guarda
cada correção. A maioria foi escrita para falhar no código antigo; alguns só puderam existir depois da correção.

## 1. Conclusão

**Nenhum número de desempenho publicado neste repositório antes de dezembro de 2026 pode ser usado.** Os motivos
principais:

1. O motor em Python nunca marcava posições abertas a mercado: uma posição que subia 10% continuava valendo o preço de
   compra. Retorno, volatilidade, Sharpe e drawdown saíam errados.
2. Havia uso de informação futura em vários pontos: cointegração estimada na amostra inteira, regime de mercado do
   último dia aplicado a toda a história, normalização e seleção de variáveis com dados de teste, e um modelo de ML
   que "previa" as barras em que tinha treinado.
3. Símbolos e parâmetros foram escolhidos olhando para o mesmo ano em que foram avaliados. Com um ano de dados, o erro
   padrão de um Sharpe anual é cerca de 1,0: um Sharpe de 1,2 não se distingue de zero.
4. No Rust, o lucro de posições vendidas era calculado errado e os limites de risco não estavam ligados a nada.

O código antigo foi corrigido nas duas linguagens. Para a pesquisa foi criado um núcleo novo (`rust/backtest`, conferido
por uma segunda implementação em `src/research`), com hipóteses registradas antes dos resultados.

## 2. Defeitos corrigidos no Python

### 2.1 Motor de backtest (`src/backtesting`)

| Defeito | Efeito | Correção | Teste (`tests/unit/backtest_correctness`) |
|---|---|---|---|
| Posições abertas nunca marcadas a mercado | Patrimônio de 100.000 onde o correto era 110.000 (medido) | Marcação em todo fechamento | `test_open_positions_are_marked_to_market` |
| Ordem executada no mesmo fechamento que gerou o sinal | Lucro com preço que já não existia (medido) | Execução na abertura seguinte; sem barra seguinte, a ordem expira | `test_orders_fill_at_next_open_not_signal_close`, `test_order_without_next_bar_expires` |
| Tamanho pedido pela estratégia ignorado | Todas operavam o mesmo tamanho (medido) | Ordem de prioridade explícita | `test_requested_size_is_honoured`, `test_strategy_position_size_parameter_is_honoured` |
| Preços de execução aleatórios e dependentes do relógio | Resultado diferente a cada rodada (medido) | Determinístico; aleatório só com semente | `test_fills_are_deterministic_and_stamped_with_bar_time`, `test_random_execution_requires_seed` |
| Símbolos alinhados por posição, não por data (`data_handler.py:296-350`) | Uma falha em um ativo misturava dias diferentes (medido) | Linha do tempo por data | `test_symbols_with_missing_bars_stay_aligned` |
| Estratégia via só 50 barras | Regras de 60 dias ou mais nunca operavam (medido) | História completa até o dia | `test_strategy_sees_whole_history` |
| Estratégias sem o método esperado eram ignoradas em silêncio | Backtest "sem operações" parecia válido (lido) | O motor recusa | `test_strategy_has_engine_entry_point` |
| Walk-forward com barra compartilhada entre treino e teste (`walk_forward.py`) | Vazamento e, na prática, erro ao rodar (medido) | Janelas semiabertas com intervalo de segurança | `test_walk_forward.py` |
| Sharpe sem incerteza, várias fórmulas divergentes | Números que não concordavam entre si | Um único módulo, erro padrão robusto e intervalo de 95% | `test_metrics.py` |
| Falta de dados disparava um script de download | Um backtest podia contatar a corretora (medido) | Erro que mostra o comando a rodar | `test_missing_data_raises_without_process_or_network` |
| Erros da estratégia só iam para o log | Falhas viravam "zero operações" | O erro interrompe a rodada | `test_strategy_exception_stops_the_backtest` |

A causalidade do motor é testada trocando o futuro por outros dados e exigindo que o passado não mude
(`test_causality.py`). O conjunto de testes foi conferido ao vazar de propósito uma barra futura: a sonda da direção da
próxima barra e o teste em ruído puro acusaram.

### 2.2 Estratégias e estatística

| Defeito | Efeito | Correção | Teste |
|---|---|---|---|
| Cointegração e razão de hedge na amostra inteira (`statistical_arbitrage.py:85,263`) | Mudar só as barras após a 200 levava o spread da barra 100 de −15,8 para 317,5 (medido) | Janela móvel de 252 barras; a posição mantém a razão da entrada | `test_strategy_is_causal` |
| Regime do último dia aplicado a toda a história | Look-ahead direto (medido) | Regime calculado dia a dia | `test_strategy_is_causal` |
| Bootstrap de níveis de preço (`monte_carlo.py:184-230`) | Desvio diário de 0,020 virava 0,188 (medido) | Bootstrap de retornos em blocos, com semente | `test_bootstrap_resamples_returns_and_keeps_dependence` |
| "Sharpe" por operação, sem custos, retornos somados (`scripts/week3_5_validation.py:64-82` e outros dois) | Número sem significado (lido) | Retornos líquidos por barra | `test_script_uses_net_per_period_returns` |
| RSI, ATR e ADX com média simples | Valores diferentes da definição de Wilder | Suavização de Wilder | `test_rsi_atr_and_adx_use_wilder_smoothing` |
| Preenchimento para trás e normalização com a amostra inteira | Dado futuro em linha passada (medido) | Recusado; normalização só com o passado | `test_indicator_is_causal` |
| Preços baixados sem declarar ajuste por dividendos e desdobramentos | Retornos falsos nas datas de evento (lido) | Ajuste explícito e gravado ao lado do dado | `test_every_bar_request_states_an_adjustment` |
| Textos com "43% de acerto, MELHOR ESTRATÉGIA", "73%", "60%+" | Nenhum resultado os sustentava | Removidos do código | `test_no_unsupported_performance_claims` |

### 2.3 Machine learning

| Defeito | Efeito | Correção | Teste (`tests/ml/test_leakage.py`) |
|---|---|---|---|
| Modelo treinava nas 120 barras que depois "previa" (`ml_ensemble_strategy.py:456-475`) | 10 acertos em 10 em um passeio aleatório (medido) | Estratégia removida | (não se aplica) |
| Validação cruzada "purgada" que não purgava (`cross_validator.py:104`) | Treino com rótulos que se sobrepõem ao teste (medido) | Purga dos dois lados e embargo | `test_purged_split_removes_overlapping_labels` |
| Padronização antes da divisão dos dados | Validação contaminada (medido) | Ajuste só nas linhas de treino | `test_scaler_for_a_fold_ignores_later_rows` |
| Seleção de variáveis na amostra inteira | Podia escolher o próprio retorno como preditor (medido) | Só treino e alvo futuro | `test_feature_selection_*` |
| 144 combinações testadas nos dados de avaliação | O melhor de 144 sempre parece bom (lido) | Script removido | (não se aplica) |

As três estratégias e o script adicionados em 2 de dezembro de 2025 foram apagados. Símbolos e parâmetros tinham sido
escolhidos nos dados de avaliação, e as vendas a descoberto foram desligadas depois de ver que perdiam. Os Sharpes
divulgados então saíram do motor com defeito.

## 3. Defeitos corrigidos no Rust

### 3.1 Risco (`rust/risk-manager`)

| Defeito | Efeito | Correção | Teste |
|---|---|---|---|
| Lucro de posição vendida (`pnl.rs:56-91`) | Vender 10 a 100 e recomprar a 90 resultava em 20 ações compradas e lucro zero, em vez de zerado e +100 (medido) | Contabilidade com sinal | `short_sell_then_cover_is_flat_with_profit`, `random_fill_sequences_match_an_independent_ledger` |
| Limites nunca recebiam dados (`lib.rs:45-61`) | Limite de posição, exposição e perda diária inertes (medido) | O serviço alimenta o verificador | `service_feeds_the_limit_checker` |
| Ordem a mercado de 1 bilhão de ações, preço NaN ou quantidade negativa passavam (`limits.rs:47-60`) | Nenhuma proteção (medido) | Tudo que é inválido é recusado | `malformed_orders_are_rejected`, `market_order_without_reference_price_is_rejected` |
| Lucro realizado somado de novo a cada atualização | Três avisos de −10 viravam −30 (medido) | Contado uma vez | `repeated_updates_do_not_accumulate_realized_pnl` |
| Circuit breaker nunca disparava | Perda sem freio (lido) | Dispara na perda e permanece travado | `circuit_breaker_trips_on_loss_and_latches` |
| Stop disparava de novo na mesma posição, e o de uma compra antiga atingia uma venda nova (`stops.rs:228-307`) | Ordens indevidas (medido) | Um disparo por posição | `stop_fires_once_per_position`, `stale_long_stop_does_not_fire_on_new_short` |

### 3.2 Execução (`rust/execution-engine`)

| Defeito | Efeito | Correção | Teste |
|---|---|---|---|
| Toda falha era reenviada, sem identificador | Risco de ordem duplicada (medido) | Um identificador por ordem e consulta antes de reenviar | `ambiguous_failure_finds_the_order_instead_of_resending` |
| Execução não consultava o risco (`lib.rs:28-35`) | Ordem sem verificação (lido) | Verificação obrigatória; sem ela, a ordem é recusada | `risk_limits_and_breaker_stop_orders_before_the_router` |
| Um único booleano separava simulado de dinheiro real | Um erro de configuração bastava para operar de verdade | Exige configuração, endereço oficial e confirmação por variável de ambiente | `live_host_needs_flag_and_exact_opt_in` |
| `cancel_order("../positions")` | Chamava o endereço que fecha todas as posições (medido) | Identificadores com barra são recusados | `path_like_order_ids_never_reach_the_broker` |
| Cancelamento recusado (HTTP 403) era reportado como sucesso (`router.rs:339`) | Ordem viva dada como cancelada (medido) | Só sucesso conta como sucesso | `cancel_succeeds_only_on_a_success_status` |
| "Paper" fingia que a ordem tinha sido executada | Desempenho simulado falso (medido) | Agora é `dry_run`: nada é enviado e nada é dado como executado | `dry_run_sends_nothing_and_is_never_filled` |
| Credenciais apareciam ao imprimir a configuração | Vazamento em log (medido) | Ocultas | `credentials_never_appear_in_debug_or_json` |

Os testes da trava de dinheiro real (`tests/unit/test_router_security.rs`) existiam, mas não estavam declarados e nunca
tinham rodado. Agora rodam.

### 3.3 Sinais, dados de mercado e banco

| Defeito | Efeito | Correção | Teste |
|---|---|---|---|
| RSI media a variação desde o primeiro preço (`indicators.rs:74-100`) | Após 39 quedas seguidas, RSI = 100 (medido) | RSI de Wilder | `rsi_matches_wilder_reference` |
| Estado compartilhado entre símbolos (`bridge.rs:80`) | Indicador de um ativo contaminava outro | Estado por símbolo | `streaming_state_is_per_symbol` |
| Valores inventados durante o aquecimento | Sinais sem dados | NaN até haver história suficiente | `warm_up_values_are_nan_not_fabricated` |
| Preços truncados (`orderbook.rs:34`) | 0,29 virava 0,28999999; 5.604 de 99.999 preços afetados (medido) | Arredondamento ao tick | `prices_are_rounded_to_the_nearest_tick` |
| Negócio atrasado fechava a barra corrente | Barras erradas (medido) | Descartado e contado | `late_trade_does_not_close_the_current_bar` |
| Serviços que não faziam nada retornavam sucesso | Falsa sensação de sistema no ar | Erro "não implementado" | `run_reports_not_implemented` |
| Banco: esquema não inicializava e datas eram ilegíveis | Métricas perdidas (medido) | Esquema e leitura corrigidos | `metric_without_symbol_is_stored`, `timestamps_round_trip_through_every_reader` |

O workspace também não compilava no Rust atual (`ethnum` 1.5.2). As latências anunciadas no README não tinham medição que
as sustentasse, e o texto descrevia partes que não existem (inferência ONNX, memória compartilhada). Tudo isso saiu.

### 3.4 Integração contínua

Os dois workflows do GitHub sempre falhavam: rodavam `cargo` em uma pasta sem projeto e testes que chamavam APIs
inexistentes. Agora verificam formatação, `clippy` sem avisos e testes no Rust, a suíte Python, a comparação entre as duas
linguagens e a presença de credenciais. O detector de credenciais foi conferido contra os arquivos antigos: ele acusa os
sete documentos em que a chave da Alpaca estava publicada.

Um dos workflows publicaria imagens Docker a cada push assim que os testes passassem. A publicação agora exige iniciar o
workflow à mão e marcar uma opção.

## 4. O novo núcleo de pesquisa

**Por que ele não olha para o futuro.** Uma estratégia não recebe os dados: recebe uma `View` presa a um dia, sem método
que devolva algo posterior. Código que tenta ler adiante não compila. A decisão tomada no fechamento só é executada na
abertura seguinte. Os testes trocam ou apagam o futuro e exigem que decisões e retornos passados não mudem em nenhum bit.

**Dados.** Carteiras de Kenneth French desde 1926, sem viés de sobrevivência, e 53 ETFs com dividendos. Um manifesto
guarda o SHA-256 de cada arquivo.

**Custos.** Corretagem e spread, aluguel de ações, e o financiamento que um investidor pessoa física recebe: o dinheiro de
uma venda a descoberto não rende nada.

**Estatística.** Erros padrão robustos a autocorrelação, correção de Holm para vários testes, Sharpe deflacionado,
bootstrap e probabilidade de sobreajuste, conferidos com `statsmodels`, `scipy`, `arch` ou força bruta.

**Protocolo.** `config/research/protocol.toml` foi registrado em commit antes de qualquer resultado; as fórmulas estão em
`config/research/conventions.md`. A avaliação final recusa arquivos não registrados e binários antigos, e grava cada
rodada em `data/research/ledger.jsonl` antes de mostrar o resultado.

### 4.1 Revisões adversariais

Um agente de IA separado, sem participação no código, tentou derrubar o núcleo novo duas vezes, sempre antes de qualquer
resultado fora da amostra. Não achou look-ahead nem erro de conta nas simulações. Na primeira vez, achou estes problemas,
corrigidos na Emenda 2:

| Achado | Sentido | Correção |
|---|---|---|
| Papers "sobreviviam" antes de pagar custos | Inflava | O veredito usa a versão ponderada por valor, líquida |
| Aluguel de 0,50% ao ano sem fonte | Inflava | 0,81% e 3,50%, com fonte, e um cenário com 3,50% em tudo |
| Momentum setorial pagava 10 bps | Inflava | 34 bps, da mesma tabela dos outros papers |
| Aprovação quase impossível: uma boa estratégia elevava a própria régua | Deflacionava | Régua fixa pelo número de tentativas; poder do teste ao lado de cada veredito |
| Etapa de decisão e construtor de dados sem testes | Desconhecido | Testes de resposta conhecida e comparação completa entre Rust e Python |
| Rodada final repetível sem rastro | Permitia inflar | Registro antes de mostrar; cada resultado diferente aumenta a exigência |
| Fator tamanho omitido; ETFs encerrados ausentes | Desconhecido | Fator incluído; limitação declarada |
| Números não comparáveis lado a lado | Inflava um pouco | O relatório diz se cada número é comparável |

Na segunda vez, não achou nada que mudasse o veredito de uma primeira rodada, mas recomendou corrigir antes de rodar
(Emenda 3):

| Achado | Sentido | Correção |
|---|---|---|
| O poder das estratégias ignorava custos: 83% impresso onde o correto era cerca de 35% | Fazia um fracasso parecer mais conclusivo | Poder calculado depois dos custos |
| `quant robustness` mostrava resultado fora da amostra sem registro | Permitia inflar | Só roda depois da rodada registrada e também é registrado |
| Apagar as estratégias reprovadas, ou afrouxar o critério, baixava a régua da rodada seguinte | Permitia inflar | Os testes de rodadas anteriores somam para sempre |
| O registro podia sumir com `git clean` | Permitia inflar | Registro vazio já versionado; sem ele, a rodada é recusada |
| Aprovação possível para quem perde do dinheiro em caixa, se a referência fosse pior ainda | Inflava | Terceira condição: retorno acima do T-bill |
| As fontes do aluguel não cobrem todos os fundos | Desconhecido | Declarado como suposição por analogia |

O registro documenta o uso honesto, mas não é uma tranca: o código é aberto e qualquer pessoa pode refazer as contas fora
dele.

### 4.2 Verificação

- **Duas implementações.** O Python foi escrito por outro agente de IA, só a partir de `conventions.md`, sem ler o Rust. As
  duas concordam em cada retorno, estatística e veredito, em mercados inventados e nos dados reais. O comparador acusa cada
  erro proposital.
- **Bugs de propósito.** 42 erros injetados no Rust (futuro visível, custo com sinal trocado, regra de aprovação frouxa,
  registro esquecido) e 38 no construtor de dados. Todos são detectados. Cinco escaparam das primeiras versões dos testes
  do Rust e dois das do construtor; os testes foram reforçados.
- **Dados sem nada a descobrir.** Em 10.000 mercados embaralhados, cada teste acusa algo em 4,2% a 5,5% das vezes, para um
  nível nominal de 5%. Alguma aprovação falsa ocorre em 0,6% dos casos, para um limite teórico de 1,0%.
- **Referências externas.** As estatísticas coincidem com `statsmodels`, `scipy` e `arch`; a probabilidade de sobreajuste,
  com uma conta por força bruta.

## 5. Resultados fora da amostra

A avaliação rodou uma única vez, em 23 de dezembro de 2026, com o protocolo já público no commit `875fbf2`.

**Depois da própria amostra e dos custos de negociação, nenhum dos 14 efeitos publicados é positivo com significância
estatística, e nenhuma das 9 estratégias foi aprovada.** Alguns papers continuam com estimativa líquida positiva, como
valor e P/L baixo, mas ela não se distingue de zero.

### 5.1 Papers

| Paper | Unidade | Publicado | Replicado na amostra | Depois da amostra, sem custos | Depois da amostra, negociável | Efeito persiste | Sobrevive aos custos | Poder |
|---|---|--:|--:|--:|--:|:-:|:-:|--:|
| Tamanho (SMB) | %/mês | +0,27 (+1,7) | +0,26 (+1,4) | +0,05 (+0,4) | +0,01 (+0,1) | não | não | 14% |
| Valor (HML) | %/mês | +0,40 (+2,9) | +0,38 (+2,4) | +0,23 (+1,2) | +0,18 (+0,9) | não | não | 16% |
| P/L baixo | %/mês | +0,56 | +0,71 (+4,1) | +0,43 (+3,6) | +0,24 (+1,5) | sim | não | 82% |
| Rentabilidade (RMW) | %/mês | +0,25 (+2,9) | +0,27 (+2,6) | +0,15 (+0,8) | +0,12 (+0,6) | não | não | 8% |
| Investimento (CMA) | %/mês | +0,33 (+4,1) | +0,32 (+3,5) | −0,03 (−0,2) | −0,14 (−0,7) | não | não | 5% |
| Momentum, decis | %/mês | +1,31 (+3,7) | +1,33 (+5,5) | +0,70 (+1,9) | +0,19 (+0,5) | não | não | 40% |
| Fator momentum | %/mês | +0,82 (+4,5) | +0,85 (+4,9) | +0,35 (+1,4) | −0,30 (−1,2) | não | não | 3% |
| Reversão de longo prazo | %/mês | +0,68 (+2,2) | +1,36 (+3,4) | +0,36 (+1,4) | −0,23 (−0,9) | não | não | 12% |
| Reversão de curto prazo | %/mês | – | +2,71 (+10,7) | +1,09 (+4,4) | −1,64 (−6,5) | sim | não | 0% |
| Baixa volatilidade | %/mês | +1,06 (+3,1) | +0,32 (+1,1) | −0,07 (−0,2) | −0,59 (−1,4) | não | não | 0% |
| Momentum setorial | %/mês | +0,43 (+4,2) | +0,30 (+1,7) | +0,37 (+1,8) | +0,17 (+0,9) | não | não | 2% |
| Mercado com controle de volatilidade | alfa, %/ano | +4,86 (+3,1) | +4,88 (+2,9) | +1,42 (+0,3) | +1,01 (+0,2) | não | não | 4% |
| Média móvel de 10 meses | ganho de Sharpe | – | +0,10 (+1,0) | +0,11 (+0,5) | +0,10 (+0,5) | não | não | 1% |
| Virada do mês | %/dia | – | +0,15 (+7,2) | +0,07 (+2,4) | +0,04 (+1,3) | não | não | 94% |

Estimativas com a estatística t entre parênteses. "Negociável" é a versão ponderada por valor, depois dos custos de
negociação e sem aluguel. Um traço marca um número publicado que mede outra coisa. Poder: chance de sobreviver aos custos se
o efeito visto na amostra fosse real.

O que isso mostra:

- **As replicações funcionam.** Dentro da amostra a maioria dos números bate com os publicados, então o fracasso posterior
  não vem de uma réplica errada. Há duas exceções: baixa volatilidade, com 0,32 contra 1,06 publicado, e reversão de longo
  prazo, que aqui dá o dobro (1,36 contra 0,68).
- **Os efeitos encolhem.** Nos 11 papers medidos em retorno mensal, a média cai de 0,80% para 0,33% ao mês, 59% a menos.
  McLean e Pontiff (2016) medem 58% depois da publicação.
- **Dois efeitos persistem antes dos custos:** P/L baixo e reversão de curto prazo. Depois dos custos, nenhum. A reversão de
  curto prazo passa a perder 1,64% ao mês.

### 5.2 Estratégias com ETFs

| Estratégia | Período | Retorno | Acima do T-bill | Volatilidade | Sharpe (intervalo de 95%) | Pior queda | Sharpe da referência | p de Holm | Poder | Veredito |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| `trend` | 2010-01 – 2026-11 | −1,9% | −3,0% | 9,0% | −0,34 (−0,80 a +0,14) | −42,2% | – | 1,000 | 7% | não aprovada |
| `sector_momentum` | 1999-12 – 2026-11 | −1,3% | −2,5% | 12,9% | −0,19 (−0,49 a +0,13) | −57,0% | – | 1,000 | 50% | não aprovada |
| `country_reversal` | 2002-03 – 2026-11 | −5,2% | −6,7% | 9,8% | −0,68 (−1,05 a −0,30) | −77,0% | – | 1,000 | 0% | não aprovada |
| `value_minus_growth` | 2000-06 – 2026-11 | −1,4% | −2,7% | 11,4% | −0,24 (−0,64 a +0,13) | −74,5% | – | 1,000 | 6% | não aprovada |
| `style_mix` | 2010-01 – 2026-11 | −3,2% | −4,7% | 5,1% | −0,92 (−1,40 a −0,44) | −45,5% | – | 1,000 | – | não aprovada |
| `moving_average` | 2006-12 – 2026-11 | +4,7% | +3,3% | 8,0% | +0,41 (+0,02 a +0,81) | −14,6% | +0,36 | 1,000 | 28% | não aprovada |
| `volatility_managed` | 2016-01 – 2026-11 | +14,9% | +13,3% | 18,9% | +0,70 (+0,17 a +1,27) | −29,7% | +0,71 | 1,000 | 0% | não aprovada |
| `turn_of_month` | 1993-03 – 2026-11 | +3,7% | +1,4% | 8,1% | +0,17 (−0,13 a +0,49) | −26,7% | +0,50 | 1,000 | 24% | não aprovada |
| `fundamental_index` | 2006-01 – 2026-11 | +10,7% | +10,3% | 19,7% | +0,52 (+0,14 a +0,96) | −60,4% | +0,54 | 1,000 | 10% | não aprovada |

Depois de corretagem, spread, aluguel e financiamento de pessoa física. Poder: chance de aprovação se o efeito publicado
fosse real, já descontados os custos.

O que isso mostra:

- **As estratégias compradas e vendidas perdem para o dinheiro em caixa.** Não é só custo: antes de qualquer custo, o maior
  Sharpe entre elas é 0,26.
- **A média móvel reduziu o risco, sem ganho comprovado.** Pior queda de 15% contra 47% de comprar e segurar as mesmas cinco
  classes, com retorno de 4,7% ao ano contra 5,8%.
- **Parâmetros vizinhos não salvam nenhuma.** Os Sharpes mudam pouco (na tendência, de −0,32 a −0,40), então a escolha dos
  parâmetros publicados não explica o resultado.
- **"Não aprovada" não quer dizer "não funciona".** Para a maioria, o teste teria pouca chance de detectar um efeito real do
  tamanho publicado. As exceções são reversão de países (t = −3,5) e a média das quatro (t = −3,9), que perderam com
  significância.

## 6. Limitações

- Esta auditoria, as revisões e as duas implementações foram feitas por agentes de IA. Nenhum especialista humano de fora as
  revisou.
- Os papers são famosos porque funcionaram: escolhê-los é olhar para trás. Isso favorece os números dentro da amostra;
  só os dados posteriores testam de verdade.
- Todos os ETFs usados existem hoje. Fundos encerrados não entram, como o FXS, fechado em fevereiro de 2020.
- `value_minus_growth` começa em junho de 2000, logo após o pico das ações de crescimento, o que a favorece.
- Impostos, disponibilidade real de ações para aluguel e impacto de ordens grandes não são modelados.
- Dados do Yahoo e de Kenneth French são revisados pelos provedores; o manifesto fixa a versão usada.
- O motor antigo em Python foi corrigido, mas as estratégias dele têm parâmetros ajustados à mão nos mesmos dados.
  Servem de exemplo, não de evidência.

## 7. Decisões que cabem ao dono do repositório

1. **Confirmar que a chave da Alpaca exposta foi apagada.** A Alpaca já a recusa, com o mesmo erro de uma chave inventada.
   Ela saiu dos documentos, mas continua no histórico do git e nos arquivos do `main` até o merge.
2. **PDFs de livros no histórico.** A pasta `Papers_livros` saiu da árvore atual, mas livros comerciais continuam no
   histórico de um repositório público.
3. **Licença.** `LICENSE` é GPL-3.0, o README antigo dizia Apache 2.0, e `Cargo.toml` e `pyproject.toml` dizem MIT.
4. **Ordens simuladas na Alpaca.** `paper_trading: true` agora não envia nada. Enviar ordens de papel exige uma decisão.
5. **Circuit breaker.** Depois de disparar, ele ainda deixa passar ordens que reduzem risco.
6. **Estratégia antiga de momentum.** Compra com 3 de 5 condições, então pode comprar com RSI perto de 10. Mantida assim.
7. **Docker.** O `docker/Dockerfile` não constrói: espera o projeto Rust na raiz e nomes de programas que não existem.
8. **Estilo do código Python antigo.** `black`, `flake8` e `mypy` apontam centenas de problemas nele e ficaram fora do CI.
9. **Arquivos sem uso**, não apagados:
   - Python: `tests/test_alpaca_quick.py` (contata a corretora ao ser importado), `src/utils/market_regime.py.week3`,
     `src/strategies/momentum.py.{backup,backup_adx,week3}`, `scripts/verify_mean_reversion_disabled.py`, `tests/pytest.ini`, `tests/unit/test_race_condition_simple.py`,
     `tests/unit/python/test_models.py`, `tests/observability/test_logging.py`, `tests/observability/test_databases.py` e
     `tests/strategies/run_improvement_tests.py`. Os cinco últimos não testam código do projeto.
   - Rust que nenhum alvo compila, em `tests/`: `lib.rs`, `fixtures/`, `property/test_order_invariants.rs`,
     `benchmarks/{critical_path,performance}_benchmarks.rs`,
     `integration/test_{observability_integration,risk_execution_observability}.rs` e
     `unit/test_{common_health,common_types,errors,execution_router,market_data_orderbook,orderbook,retry,risk_limits,risk_manager,security_fixes,slippage,types}.rs`.
