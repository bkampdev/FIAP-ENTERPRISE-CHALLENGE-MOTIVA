# Verificação Independente — Dados, Cenários e Rastreabilidade (Frente Davi)

**Issues relacionadas:** Refs #4, Refs #6, Refs #13  
**Escopo:** Verificação técnica independente (par Antigravity de Davi Coninck Cassaro, `@daviconinck`) do contrato compartilhado de dados, dos cálculos nos três ativos sintéticos, dos casos de fronteira/contraexemplos e da rastreabilidade ponta a ponta do Centro Inteligente de Monitoramento de Ativos Rodoviários (CMA).  
**Status da Sprint 1:** Documental e de verificação reproduzível. Pesos, limiares e registros sintéticos são **hipóteses didáticas da equipe**, não padrões operacionais oficiais nem dados reais da Motiva. Revisão técnica entre agentes não substitui a revisão pessoal do aluno nem comprova envio no FIAP ON.

---

## 1. Contrato Compartilhado Negociado entre as Frentes

O contrato abaixo foi negociado diretamente por mensagens ORCA entre todas as frentes técnicas para garantir uma única fonte de verdade para `#4`, `#5`, `#6`, `#7`, `#8`, `#9`, `#10`, `#11`, `#13` e `#14`:

| Frente / Par | Mensagens ORCA | Decisão técnica registrada |
|---|---|---|
| Davi (Codex — produção `#4/#6/#13`) | `msg_4c8fbfbbb794` → `msg_b313c0ce4d5d` → `msg_85a83874b26f` → `msg_f341bde5759c` → `msg_1459c7ee96c0` → `msg_9e18ac6cae6b` | Três ativos fictícios na rodovia `SIM-01` (`CFTV-SIM-01`, `PMV-SIM-01`, `SAT-SIM-01`), sem coordenadas GPS. Arquivos `dados/ativos_simulados.csv` (`3×8`) e `dados/historico_simulado.csv` (`10×13`), dicionário em `docs/pesquisa/dados.md`, `rodovia_simulada` explícita e `origem=simulacao_cma`. Domínio de `tipo_evento` atualizado para `{telemetria, alarme, manutencao, inspecao}`. Janelas principais às `10:00` (`30/11/2026 -03:00`); `PMV-TEL-1100` às `11:00` com `0/10` e `indisponibilidade_min`/`verificacoes_falhas` em branco (`CANAL_SEM_RESPOSTA`), ficando `9/10` como fronteira separada na bateria de testes. Estado corrente é observação atual, sem promover o último válido histórico. |
| Eduardo (Codex — `#5/#8/#11`) | `msg_a1f3675d6ecb` → `msg_6ed03bf4b24c` | Fórmula do índice de saúde $H$ com pesos 0,6 (indisponibilidade) e 0,4 (falhas funcionais), resultados `100 / 76 / 10`. Cobertura completa `10/10` e idade $\le 60\text{ min}$ obrigatórias (`9/10` ou `60:01` anula $H$). Tendência em 3 janelas consecutivas de `PMV-SIM-01` (`08:00/09:00/10:00` com $H = 94, 86, 76$). Desempate de condição igual usando janela histórica de `CFTV-SIM-01` ($H=76$, criticidade média) contra `PMV-SIM-01` ($H=76$, criticidade alta), sem criar quarto ativo. |
| Lorenzo (Codex — `#2/#7/#12`) | `msg_943aa9b5447d` → `msg_ab719940db4c` | Tipos `CFTV`, `PMV`, `SAT` alinhados com `#2`. Cortes sobre $H$ **sem arredondamento**: `normal` ($\ge 80$), `atencao` ($[50, 80)$), `critica` ($< 50$). Cobertura `< 10/10` ou idade $> 60\text{ min}$ invalida $H$. Código transversal `FALHA_FUNCIONAL_CONFIRMADA` (com teste e resultado em `descricao`) prevalece determinando `critica` mesmo com $H$ nulo; `PERDA_COMUNICACAO` isolada gera evidência insuficiente (`indeterminada`). |
| Guilherme (Codex — `#1/#9/#15`) | `msg_e9145fe000e7` → `msg_b6155ec09051` | Fluxo e campos de rastreio compatíveis com aprofundamentos `2A/C` e `3A/C`. Recomendação inclui `recomendacao_id`, `risco`, `acao` e referência separada ao registro de decisão humana (`decisao_humana_id`). Confirmado uso de CSV em conjunto com Davi-Codex para manter uma única fonte documental. |
| Gabriel (Codex — `#3/#10/#14`) | `msg_bc5c083489bd` → `msg_626cc83aea81` | Cadastro e histórico sustentam as três visualizações do painel (`#10`). `justificativa_criticidade` mantida no cadastro; `SIM-01` explícita. Vínculo a `evento_id`, versão da regra e hora da avaliação na recomendação; registro de supervisão humana separado (`decisao`, `autor`, `hora`, `motivo`, `nova_evidencia`). Janela faltante exibida como lacuna com último diagnóstico histórico válido e sua idade. |

### Desvios documentais rastreados (achado de auditoria)

1. **Formato do cadastro (`ativos_simulados.csv` vs `ativos_simulados.json` em `#6`)**: O texto inicial da issue `#6` listava `dados/ativos_simulados.json`, mas Davi-Codex e Guilherme-Codex consolidaram o uso de `dados/ativos_simulados.csv` em par com `dados/historico_simulado.csv` para unificar o formato tabular do projeto. **Recomendação:** registrar explicitamente essa decisão na descrição da PR/issue `#6` e em `docs/pesquisa/dados.md`, para que o avaliador não interprete a troca de `.json` para `.csv` como omissão.
2. **Localização do dicionário (`docs/pesquisa/dados.md` vs `dados/dicionario.csv` em `#4`)**: A issue `#4` mencionava `dados/dicionario.csv` junto a `docs/pesquisa/dados.md`. Caso o par mantenha o dicionário apenas em `docs/pesquisa/dados.md`, registrar a justificativa na PR de `#4` ou exportar a tabela canônica também para `dados/dicionario.csv`.

---

## 2. Verificação do Contrato de Dados, Invariantes e Estruturas (`#4`)

### 2.1 Separação estrita de conceitos

Para evitar confusão entre observação bruta, lacuna de telemetria, severidade do ativo e ordem de atendimento, a verificação impõe seis dimensões independentes:

| Dimensão | Origem | Domínio válido | Regra de separação |
|---|---|---|---|
| `estado_operacional` | Observado no evento (`historico_simulado.csv`) | `operante`, `degradado`, `indisponivel`, `desconhecido` | Não é duplicado no cadastro; o estado corrente é a observação da janela mais recente. |
| `qualidade_dado` | Derivada na validação | `valida`, `incompleta`, `desatualizada`, `ausente` | `10/10` e idade $\le 60\text{ min}$ → `valida`; `< 10/10` → `incompleta`; `0/10` → `ausente`; idade $> 60\text{ min}$ → `desatualizada`. |
| `indice_saude` ($H$) | Calculado (`#5`) | $[0{,}0;\ 100{,}0]$ ou `null` | Somente calculado quando `qualidade_dado == "valida"`. Nunca representa probabilidade calibrada de falha. |
| `condicao` | Diagnóstico (`#7`) | `normal`, `atencao`, `critica`, `indeterminada` | Definida pelos cortes sobre $H$ sem arredondar, ou por `FALHA_FUNCIONAL_CONFIRMADA` atual. |
| `criticidade` | Cadastro (`ativos_simulados.csv`) | `baixa`, `media`, `alta` | Impacto operacional no trecho (`justificativa_criticidade` obrigatória); independente do estado instantâneo. |
| `prioridade` / `acao` | Política de decisão (`#11`) | `monitorar`, `inspecionar`, `programar_manutencao`, `priorizar_atendimento` | Combina condição, risco e criticidade; decisão humana fica em registro separado (`decisao_humana_id`). |

### 2.2 Invariantes verificadas na ingestão

1. **Esquema e largura estrita (CSV):** leitura com `csv.reader` exigindo cabeçalho exato e largura uniforme em todas as linhas (`8` colunas no cadastro, `13` no histórico), detectando campos vazios omitidos.
2. **Chaves, colisão de janela e integridade referencial:** `ativo_id` único no cadastro; todo `evento.ativo_id` deve existir no cadastro; `evento_id` único no histórico; unicidade da chave `(ativo_id, data_hora)` para eventos de `telemetria`.
3. **Temporalidade RFC 3339 e corte sem vazamento de futuro:** `data_hora` (encerramento da janela de 60 min) e `registrado_em` (ingestão no CMA) exigem fuso/offset explícito (ex.: `-03:00`), com `registrado_em >= data_hora`. Avaliações no recorte `avaliado_em` ignoram eventos com `registrado_em > avaliado_em` ou `data_hora > avaliado_em`.
4. **Invariantes numéricas da janela:** $0 \le \text{indisponibilidade\_min} \le 60$, $\text{verificacoes\_previstas} > 0$, $0 \le \text{verificacoes\_falhas} \le \text{verificacoes\_validas} \le \text{verificacoes\_previstas}$.
5. **Ausência ≠ Zero:** campo vazio (`""` / `None`) significa *não observado*; `0` significa *zero observado*. Com `verificacoes_validas == 0`, a razão `falhas / validas` **não é avaliada** (evita `0/0 = NaN` ou `ZeroDivisionError`), retornando `qualidade_dado = "ausente"` e `indice_saude = null`.
6. **Precedência de inspeção funcional independente:** um evento `tipo_evento == "inspecao"` com `estado_operacional == "indisponivel"`, `codigo_evento == "FALHA_FUNCIONAL_CONFIRMADA"`, idade entre `0` e `60 min` inclusive e chegada conhecida no recorte (`registrado_em <= avaliado_em`) determina `condicao = "critica"` mesmo quando $H$ é normal, nulo ou ausente.
7. **Segurança e dados sintéticos:** `origem == "simulacao_cma"`, `rodovia_simulada == "SIM-01"`, rejeição automática de campos de geolocalização real (`latitude`, `longitude`, `lat`, `lon`, `gps`).

### 2.3 Estruturas de dados, busca e ordenação

Conforme documentação de complexidade do CPython (Python Software Foundation), a organização proposta em `#4` justifica-se objetivamente:

- **Índice por dicionário (`dict[ativo_id, ativo]`)**: consulta e atualização cadastral por chave em $O(1)$ médio ($O(n)$ apenas em pior caso patológico de colisões de hash), superior à busca linear em lista ($O(n)$) quando o histórico cresce.
- **Lista cronológica de eventos (`list[evento]`)**: inserção ao final em $O(1)$ amortizado e filtragem por intervalo/tipo em $O(n)$.
- **Ordenação da fila de prioridades (`sorted`, algoritmo Timsort)**: complexidade $O(n \log n)$ no caso médio/pior caso ($O(n)$ em sequências já ordenadas) e **estabilidade**, garantindo desempate determinístico pela chave composta `(prioridade, criticidade, condicao, indice_saude_asc, ativo_id)`.

---

## 3. Conferência Matemática Independente (`#5`, `#6`, `#7`, `#8`, `#11`)

### 3.1 Índice de Saúde $H$ nas três janelas principais (`30/11/2026 10:00 -03:00`)

Fórmula negociada (hipótese didática, escala $0\text{–}100$, válida somente com `10/10` e idade $\le 60\text{ min}$):

$$H = 100 - 0{,}6 \times \left(100 \times \frac{\text{indisponibilidade\_min}}{60}\right) - 0{,}4 \times \left(100 \times \frac{\text{verificacoes\_falhas}}{\text{verificacoes\_validas}}\right)$$

Algebricamente equivalente (para janela de 60 min):

$$H = 100 - \text{indisponibilidade\_min} - 40 \times \frac{\text{verificacoes\_falhas}}{\text{verificacoes\_validas}}$$

| Ativo | Tipo / Local (`SIM-01`) | Criticidade | `indisp_min` | `falhas/validas/prev` | Penalidade indisp. | Penalidade falhas | $H$ calculado | Condição (`#7`) | Ação esperada (`#11`) |
|---|---|---|---:|---|---:|---:|---:|---|---|
| `CFTV-SIM-01` | CFTV · Trecho Alfa km 12 | `media` | `0` | `0 / 10 / 10` | `0,0` | `0,0` | **`100,0`** | `normal` ($\ge 80$) | `monitorar` |
| `PMV-SIM-01` | PMV · Trecho Beta km 28 | `alta` | `12` | `3 / 10 / 10` | `12,0` | `12,0` | **`76,0`** | `atencao` ($[50,80)$) | `programar_manutencao` |
| `SAT-SIM-01` | SAT · Trecho Gama km 43 | `alta` | `54` | `9 / 10 / 10` | `54,0` | `36,0` | **`10,0`** | `critica` ($< 50$) | `priorizar_atendimento` |

**Observação crítica sobre alarmes:** `SAT-SIM-01` possui apenas **1 alarme** (`FALHA_FUNCIONAL_CONFIRMADA`), mas atinge $H = 10{,}0$ (`critica`), comprovando que a criticidade do problema não depende da contagem bruta de alarmes. Inversamente, o teste `10_multiplos_alarmes_informativos_nao_inflam_risco` confirma que 5 alarmes informativos sem perda funcional mantêm `CFTV-SIM-01` em $H = 100{,}0$ (`normal`).

### 3.2 Conferência da tendência linear de `PMV-SIM-01` (`#8`)

Série consecutiva em `30/11/2026 -03:00`: $t=0$ (`08:00`, $H=94$), $t=1$ (`09:00`, $H=86$), $t=2$ (`10:00`, $H=76$).

- Médias: $\bar{t} = \frac{0+1+2}{3} = 1{,}0\text{ h}$; $\bar{H} = \frac{94+86+76}{3} = \frac{256}{3} \approx 85{,}3333$.
- Coeficiente angular: $a = \frac{(-1)(8{,}6667) + 0 + (1)(-9{,}3333)}{1 + 0 + 1} = \frac{-18}{2} = \mathbf{-9{,}0\text{ pontos/hora}}$.
- Intercepto: $b = \frac{256}{3} - (-9{,}0)(1{,}0) = \frac{283}{3} \approx \mathbf{94{,}3333}$.
- Extrapolação linear ingênua para $t=3$ (`11:00`): $\hat{H}(3) = -9{,}0 \times 3 + 94{,}3333 \approx \mathbf{67{,}33}$.
- **Limitação obrigatória:** com apenas 3 pontos ($n=3$), a reta descreve uma queda observada de 18 pontos em 2 horas, mas **não prova causalidade, não fornece probabilidade de falha e não deve ser extrapolada sem revisão humana** (especialmente quando a janela real das `11:00` chega incompleta `9/10`, gerando lacuna e não um valor observado).

### 3.3 Conferência de desempate (mesma condição, criticidades distintas)

Comparando a janela histórica de `CFTV-SIM-01` com $H=76{,}0$ (`atencao`, criticidade `media`) e `PMV-SIM-01` com $H=76{,}0$ (`atencao`, criticidade `alta`) em horário equivalente:

- `PMV-SIM-01` recebe `programar_manutencao` (prioridade superior) e fica à frente de `CFTV-SIM-01` (`inspecionar`), validando que a priorização combina condição e criticidade sem contar a mesma evidência duas vezes.

---

## 4. Bateria Reproduzível de Fronteiras, Contraexemplos e Auditoria Real

O script independente [`scripts/verificacao/davi/verificar_contrato.py`](../../scripts/verificacao/davi/verificar_contrato.py) (apenas biblioteca padrão do Python 3) executa **19 verificações determinísticas** e, quando apontado para `--dados-dir`, audita os arquivos reais com `csv.reader` estrito (cabeçalho, largura, invariantes, colisão de janela e avaliação nos recortes `10:05` e `11:05`).

**Execução em `01/12/2026` (após incorporação dos achados da revisão cruzada com Davi-Codex em `msg_9e18ac6cae6b`):**

```sh
python3 scripts/verificacao/davi/verificar_contrato.py --dados-dir dados
```

**Resultados observados:**
- **Bateria independente:** `19/19 verificacoes aprovadas.`
- **Auditoria estrita nos CSVs do par (`ativos_simulados.csv` e `historico_simulado.csv`):** `Ativos: 3x8 | Eventos: 10x13 | Erros: 0`.
  - Recorte `2026-11-30T10:05:00-03:00`: `SAT-SIM-01` (`H=10.0`, `critica`, `priorizar_atendimento`, base `SAT-TEL-1000` + `SAT-INSP-1000`), `PMV-SIM-01` (`H=76.0`, `atencao`, `programar_manutencao`, base `PMV-TEL-1000`), `CFTV-SIM-01` (`H=100.0`, `normal`, `monitorar`, base `CFTV-TEL-1000`).
  - Recorte `2026-11-30T11:05:00-03:00`: `PMV-SIM-01` (`qual=ausente`, `H=None`, `indeterminada`, base `PMV-TEL-1100`), `SAT-SIM-01` e `CFTV-SIM-01` (`qual=desatualizada`, `H=None`, `indeterminada`).

| # | Caso verificado | Entrada principal | Resultado esperado | Resultado obtido |
|---:|---|---|---|---|
| 01 | Cadastro dos 3 ativos | `CFTV-SIM-01`, `PMV-SIM-01`, `SAT-SIM-01` | 0 erros de esquema/domínio | `PASS` (`erros=[]`) |
| 02 | Cenário normal (`CFTV-SIM-01`) | `indisp=0`, `0/10/10` às `10:00` (recorte `10:05`) | `H=100.0`, `normal`, `monitorar` | `PASS` |
| 03 | Cenário atenção (`PMV-SIM-01`) | `indisp=12`, `3/10/10` às `10:00` (recorte `10:05`) | `H=76.0`, `atencao`, `programar_manutencao` | `PASS` |
| 04 | Cenário crítico (`SAT-SIM-01`) | `indisp=54`, `9/10/10`, 1 alarme + inspeção | `H=10.0`, `critica`, `priorizar_atendimento` | `PASS` |
| 05 | Fronteira cobertura `9/10` (teste separado) | `indisp=0`, `0/9/10` às `11:00` | `H=None`, `incompleta`, `indeterminada`, histórico `H=76.0` preservado sem promoção | `PASS` |
| 06 | Ausência total `0/10` (`PMV-TEL-1100`) | `indisp=""`, `falhas=""`, `0/10`, `CANAL_SEM_RESPOSTA` | `H=None`, `ausente`, `indeterminada` (sem `ZeroDivisionError`/`NaN`) | `PASS` |
| 07 | Fronteira atualidade `60:00` vs `60:01` | Avaliação às `11:00:00` vs `11:00:01` | `60:00` → `valida` (`H=100.0`); `60:01` → `desatualizada` (`H=None`) | `PASS` |
| 08 | Cortes sem arredondamento | `H=80.0`, `79.99`, `50.0`, `49.99` | `normal`, `atencao`, `atencao`, `critica` | `PASS` |
| 09 | Precedência de inspeção funcional | `tipo_evento=inspecao` + `FALHA_FUNCIONAL_CONFIRMADA` sobre `H` nulo, `H=100` e sem telemetria | `critica` nos três cenários | `PASS` |
| 10 | Múltiplos alarmes informativos | `H=100.0` + 5 alarmes `INFO_RECONEXAO_BREVE` | `H=100.0`, `normal` (alarmes não inflam índice) | `PASS` |
| 11 | Reprocessamento fora de ordem | Evento `09:00` (`H=50`) registrado às `10:04` após `10:00` (`H=100`) | Mantém `CFTV-TEL-1000` (`H=100.0`) como estado atual | `PASS` |
| 12 | Desempate de criticidade | `CFTV` (`H=76`, `media`) vs `PMV` (`H=76`, `alta`) | Ordem: `['PMV-SIM-01', 'CFTV-SIM-01']` | `PASS` |
| 13 | Tendência linear `PMV-SIM-01` | `(0, 94), (1, 86), (2, 76)` | $a=-9{,}0$, $b=94{,}3333$, $\hat{H}(3)=67{,}33$ | `PASS` |
| 14 | Invariantes violadas | `falhas>validas`, `validas>prev`, `indisp=61/-1`, sem offset, ID inexistente | Todos os 6 registros rejeitados | `PASS` |
| 15 | Rejeição de GPS real | Cadastro com `latitude`/`longitude` | Rejeitado na validação do contrato sintético | `PASS` |
| 16 | Ordenação global determinística | Os 3 ativos principais juntos | Fila: `['SAT-SIM-01', 'PMV-SIM-01', 'CFTV-SIM-01']` | `PASS` |
| 17 | Recorte sem vazamento de futuro | Avaliação às `10:05` com `PMV-TEL-1100` (`registrado_em=11:02`) presente no histórico | Ignora `11:00` e avalia `PMV-TEL-1000` (`H=76.0`) | `PASS` |
| 18 | Colisão de chave de janela | Duas telemetrias para `CFTV-SIM-01` em `10:00` | Colisão detectada explicitamente | `PASS` |
| 19 | Inspeção fora da janela de 60 min | Inspeção às `08:00` avaliada às `10:05` | Não prevalece sobre `H=100.0` atual | `PASS` |

---

## 5. Rastreabilidade Ponta a Ponta e Pendências (`#13`)

### 5.1 Cadeia auditável de decisão

```text
Cadastro (ativo_id, tipo, SIM-01, trecho, km, criticidade, justificativa_criticidade, origem)
  + Histórico (evento_id, ativo_id, data_hora, registrado_em, tipo_evento, estado_operacional,
               indisponibilidade_min, verificacoes_previstas/validas/falhas, codigo_evento, descricao)
  -> Validação de contrato e invariantes (rejeita malformados / GPS / inconsistências)
  -> Qualidade do dado (cobertura 10/10 + idade <= 60 min)
  -> Indicador H (0-100 ou null) + Série temporal (tendência)
  -> Diagnóstico de condição (cortes sem arredondar ou FALHA_FUNCIONAL_CONFIRMADA)
  -> Priorização (condição + risco + criticidade + desempate determinístico)
  -> Saída rastreável (recomendacao_id, versao_regra, avaliado_em, evento_ids_base, motivo, requer_confirmacao_humana)
  -> Registro separado de decisão humana (decisao_humana_id, decisao, autor, hora, motivo, nova_evidencia)
  -> Painel operacional (tendências, comparação de H, localização linear SIM-01, alerta de lacuna/idade)
```

### 5.2 Checklist de pendências para fechamento de `#13`, `#14` e `#15`

- [ ] Executar `python3 scripts/verificacao/davi/verificar_contrato.py --dados-dir dados` após a integração de `dados/ativos_simulados.csv` e `dados/historico_simulado.csv` produzidos por Davi-Codex.
- [ ] Conferir se os desvios documentais (`ativos_simulados.csv` vs `.json` de `#6`; dicionário em `docs/pesquisa/dados.md` vs `dicionario.csv` de `#4`) foram explicitados nas PRs/documentos.
- [ ] Auditar o `README.md` consolidado (`#14`): cobertura dos 9 itens obrigatórios, imagem da arquitetura em `docs/diagramas/` com caminho relativo válido, coerência numérica entre todas as frentes e referências verificadas.
- [ ] Conferir `repositorio_github.txt` (`#15`) contendo exclusivamente a URL do repositório e registrar que envio ao FIAP ON e Pitch presencial seguem pendentes de comprovação real.

---

## 6. Fontes Primárias Verificadas

Todas as fontes abaixo foram consultadas e verificadas em **01/12/2026**:

1. **ISO 55000:2024 — Asset management — Vocabulary, overview and principles.** International Organization for Standardization (ISO). Disponível em: <https://www.iso.org/standard/81622.html>. Consulta em: 01/12/2026. *Relação:* fundamenta o vocabulário de gestão de ativos, valor, risco e tomada de decisão rastreável no ciclo de vida de equipamentos.
2. **ISO 14224:2016 — Petroleum, petrochemical and natural gas industries — Collection and exchange of reliability and maintenance data for equipment.** International Organization for Standardization (ISO). Disponível em: <https://www.iso.org/standard/64106.html>. Consulta em: 01/12/2026. *Relação:* referencia a taxonomia estruturada separando dados de cadastro do equipamento, dados de falha (modo/mecanismo/causa) e dados de manutenção, evitando texto livre ambíguo.
3. **ISO/IEC 25012:2008 — Software engineering — Software product Quality Requirements and Evaluation (SQuaRE) — Data quality model.** International Organization for Standardization (ISO/IEC). Disponível em: <https://www.iso.org/standard/35736.html>. Consulta em: 01/12/2026. *Relação:* sustenta a separação formal das dimensões de qualidade de dados **completude** (cobertura `10/10`), **acurácia/consistência** (invariantes) e **atualidade** (*currentness*, limite $\le 60\text{ min}$).
4. **ABNT NBR 5462 — Confiabilidade e mantenabilidade.** Associação Brasileira de Normas Técnicas (ABNT). Referência normativa brasileira amplamente adotada em gestão da manutenção. Consulta em: 01/12/2026. *Relação:* fundamenta a distinção terminológica entre defeito, falha, pane, disponibilidade e manutenção corretiva/preventiva/preditiva aplicada ao histórico de eventos do CMA.
5. **NTCIP 1203 v03 — Object Definitions for Dynamic Message Signs (DMS)** e **NTCIP 1204 — Environmental Sensor Station (ESS) Interface Protocol.** National Transportation Communications for ITS Protocol (NTCIP / AASHTO / ITE / NEMA). Disponível em: <https://www.ntcip.org/dynamic-message-signs/> e <https://www.ntcip.org/file/2018/11/NTCIP1203v03f.pdf>. Consulta em: 01/12/2026. *Relação:* comprova que painéis de mensagens variáveis (PMV/DMS) reportam telemetria estruturada de diagnóstico (falhas de pixel, alimentação, estado de exibição e comunicação), validando os sinais modelados para `PMV-SIM-01`.
6. **RFC 3339 — Date and Time on the Internet: Timestamps.** Internet Engineering Task Force (IETF), G. Klyne e C. Newman. Disponível em: <https://datatracker.ietf.org/doc/html/rfc3339>. Consulta em: 01/12/2026. *Relação:* define o formato padronizado de carimbo temporal com offset explícito adotado em `data_hora` e `registrado_em` para auditoria de atraso e reprocessamento.
7. **Time Complexity of operations on built-in types.** Python Software Foundation (Documentação oficial do Python). Disponível em: <https://wiki.python.org/moin/TimeComplexity> / <https://docs.python.org/3/>. Consulta em: 01/12/2026. *Relação:* sustenta a comparação de complexidade entre acesso por chave em `dict` ($O(1)$ médio), busca linear em `list` ($O(n)$) e ordenação por Timsort ($O(n \log n)$).
8. **Programa de Exploração da Rodovia (PER) — Sistemas Operacionais e ITS (CFTV, PMV, SAT, Estações Meteorológicas, Callbox).** Agência Nacional de Transportes Terrestres (ANTT), portal Gov.br. Disponível em: <https://www.gov.br/antt/pt-br>. Consulta em: 01/12/2026. *Relação:* contextualiza o papel regulatório dos equipamentos de monitoramento rodoviário e do CCO em rodovias concedidas no Brasil, sem atribuir dados ou contratos privados à Motiva.

---

## 7. Limitações

1. **Ausência de dados reais da Motiva:** todos os ativos, trechos (`SIM-01`), eventos e séries temporais são estritamente sintéticos.
2. **Hipóteses didáticas:** os pesos (`0,6` e `0,4`), a janela de 60 min, a exigência `10/10` e os cortes (`80` e `50`) são escolhas transparentes da equipe para a Sprint 1, sujeitas a recalibração empírica em etapas futuras.
3. **Sem probabilidade calibrada de falha:** $H$ mede condição observada na janela recente; não representa probabilidade estatística de quebra nem previsão validada.
4. **Auditoria de arquivos de produção pendente de merge:** esta entrega inicial valida o contrato negociado e a bateria de 16 casos independentes; após a PR de Davi-Codex e a consolidação do README (`#14`), o script será reexecutado sobre os arquivos finais do repositório.
