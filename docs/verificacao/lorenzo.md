# Verificação Independente — Frente Lorenzo Mendes Rocha (#2, #7, #12)

> **Escopo e natureza do documento:** Esta é uma entrega complementar de **verificação técnica independente e reproduzível** vinculada às issues [#2](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/2), [#7](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/7) e [#12](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/12) da Sprint 1 (documental) do Enterprise Challenge 2026 — Motiva + FIAP.
> Este documento **não substitui** os arquivos de produção da frente (`docs/pesquisa/equipamentos.md`, `docs/pesquisa/diagnostico.md` e `docs/revisao-fontes.md`) e **não equivale à revisão pessoal humana do aluno**.

---

## 1. Objetivo e critérios desafiados

A verificação independente foca em quatro pontos críticos exigidos pelo enunciado e pelas issues #2, #7 e #12:

1. **Lastro primário de equipamentos (#2):** conferir se cada modo de falha, sinal observável e impacto operacional dos ativos rodoviários (PMV, CFTV, SAT e Estação Meteorológica/SCA) está apoiado em normas técnicas oficiais ou documentação primária verificável, separando falha interna, falta de alimentação, perda de comunicação e evento externo.
2. **Regras de diagnóstico, fronteiras e dados insuficientes (#7):** testar cenários de limite inclusivo/exclusivo, telemetria ausente, telemetria expirada (TTL), códigos sentinela de erro de sensor e entradas fora de domínio, comprovando que **ausência de alarmes ou de telemetria nunca equivale a ativo saudável**.
3. **Combate à falácia da contagem de alarmes e desacoplamento (#7 ↔ #5/#11):** verificar explicitamente casos adversariais — muitos alarmes de baixa severidade sem degradação crítica versus 0–1 alarme com falha crítica/silenciosa — e garantir que `condicao` (diagnóstico) permaneça separada de `criticidade` e `prioridade` (issue #11).
4. **Auditoria de fontes e coerência entre frentes (#12):** estabelecer protocolo objetivo de checagem de links, diferenciação entre fato/hipótese/simulação e alinhamento de vocabulário entre cadastro (#4/#6), índice (#5), diagnóstico (#7), priorização (#11), arquitetura (#9) e painel (#10).

---

## 2. Pesquisa complementar e conferência de fontes primárias (#2 e #12)

Todas as URLs abaixo foram consultadas e verificadas com resposta **HTTP 200** em **01/12/2026** (exceto a página da ISO, que retornou HTTP 403 para cliente automatizado e é registrada com essa limitação explícita). Nenhum dado operacional privado da Motiva foi utilizado ou presumido.

### 2.1 Matriz de verificação técnica por tipo de ativo rodoviário

| Ativo rodoviário | Norma / Fonte primária verificada | Falha interna vs. energia/comunicação/externa | Sinais observáveis verificáveis em norma | Impacto operacional | Limite da telemetria |
|---|---|---|---|---|---|
| **PMV** (Painel de Mensagens Variáveis / DMS) | **NTCIP 1203** (*Object Definitions for Dynamic Message Signs*, AASHTO/ITE/NEMA) | **Interna:** falha de diodo/pixel LED (`stuck on`, `stuck off`, erro de cor/elétrico, falha parcial de cluster). **Energia/Comm:** perda de alimentação do gabinete ou falha de polling SNMP. **Externa:** ofuscamento solar, dano físico. | `pixelFailureTable` (coordenadas X/Y e bitmask `pixelFailureStatus`), teste ativo (`pixelTest`) e monitoramento em segundo plano (`messageDisplay`) sem interromper a mensagem ativa. | Mensagem ilegível ou incorreta em trecho crítico; redução da eficácia de alertas de acidente, obras ou congestionamento. | Contagem de pixels com defeito isolada não mede automaticamente legibilidade sem saber agrupamento (cluster) e criticidade da mensagem. |
| **CFTV** (Câmera de monitoramento / CCTV) | **NTCIP 1205** (*CCTV Camera Control*) + **NTCIP 1201** (*Global Object Definitions*) | **Interna:** falha de atuador PTZ/lente/foco/íris, aquecimento interno ou fonte. **Energia/Comm:** queda de PoE/alimentação, perda de enlace/vídeo. **Externa:** obstrução óptica, neblina, chuva intensa, vibração de poste. | NTCIP 1205 padroniza controle (`cctvPosition`, `cctvPreset`, `cctvLens`); saúde básica depende de objetos globais (NTCIP 1201). Métricas finas (temperatura interna, fonte/PoE, tampa) dependem de MIB específica do fabricante. | Perda de visibilidade do CCO sobre incidentes, atraso na detecção visual e na confirmação de ocorrências em campo. | **Achado de verificação:** não afirmar que NTCIP 1205 sozinho entrega temperatura interna ou tensão PoE — isso exige extensão/MIB do fabricante ou módulo dedicado. |
| **SAT** (Sistema de Análise de Tráfego — laço indutivo / radar) | **FHWA Traffic Detector Handbook** (3ª ed., Vol. I `FHWA-HRT-06-108` e Vol. II `FHWA-HRT-06-139`) | **Laço indutivo:** circuito aberto (fio rompido no pavimento), curto à terra (umidade/isolamento < 50–100 MΩ), deriva de indutância fora da janela (20–150 μH), diafonia (*crosstalk*). **Radar:** desalinhamento mecânico (vento/impacto), obstrução no radome, reflexão multipercurso (*clutter*), surto elétrico/comm. | Diagnóstico digital de amplificador de laço (*Open Loop*, *Short Loop*, *Loop Fail Output*), medição de resistência de isolamento (Megger) e indutância; em radar, razão sinal-ruído, piso de ruído e consistência de fluxo (volume zerado/congelado). | Perda de contagem volumétrica, velocidade e classificação veicular; degradação da detecção de congestionamento e incidentes. | Volume zerado pode ser ausência de tráfego real (madrugada) ou sensor travado/obstruído; exige cruzamento temporal e checagem de status. |
| **SCA / RWIS** (Estação Meteorológica Rodoviária / ESS) | **NTCIP 1204** (*Environmental Sensor Station Interface Protocol*) + **FHWA RWIS/ESS** | **Interna:** erro elétrico (`shortCircuit`), cabo cortado (`cutCable`), sem resposta (`noResponse`). **Externa:** lente suja/obstruída (`dirtyLens`) em sensor óptico de pista, intempéries extremas. | `essPavementSensorError` e `essSubSurfaceSensorError` (enumeração: `other`, `none`, `noResponse`, `cutCable`, `shortCircuit`, `dirtyLens`) + **valores sentinela fora de faixa** (`1001` para erro de temperatura, `101` para erro de umidade em %). | Perda de visibilidade sobre pista molhada/escorregadia, neblina ou vento forte; risco de decisão tardia em alertas climáticos. | **Achado crítico:** se o pipeline não filtrar sentinelas NTCIP 1204 (`1001` ou `101`), médias e índices de saúde sofrem distorção silenciosa ou geram falso diagnóstico. |

### 2.2 Contexto regulatório e arquitetural verificado

- **ANTT — Programa de Exploração da Rodovia (PER):** No marco regulatório brasileiro de concessões rodoviárias federais (`gov.br/antt`), equipamentos ITS como PMV, CFTV, SAT e Callbox/telessuporte integram os sistemas de gestão de tráfego e atendimento ao usuário, sujeitos a requisitos de disponibilidade e prazos de restabelecimento definidos em cada contrato de concessão. **Limite:** contratos específicos da Motiva não são públicos neste repositório; portanto, metas percentuais exatas ou SLAs contratuais da Motiva não devem ser inventados.
- **ISO 13374-1 (OSA-CBM):** Divide o monitoramento baseado em condição em seis blocos sequenciais: Aquisição de Dados (DA) → Manipulação de Dados (DM) → Detecção de Estado (SD) → Avaliação de Saúde/Diagnóstico (HA) → Prognóstico (PA) → Geração de Recomendações (AG). Essa separação normativa sustenta diretamente o contrato do grupo: **#4/#6** cobrem DA/DM, **#5** cobre o indicador numérico de condição, **#7** cobre SD/HA (classificação `normal`/`atencao`/`critica`/`dados_insuficientes`), **#8** apoia PA (tendência) e **#11** cobre AG (priorização combinando condição, risco e criticidade).

### 2.3 Registro de fontes primárias verificadas

| # | Título | Instituição / Autor | URL | Consulta e status | Afirmação sustentada |
|---|---|---|---|---|---|
| 1 | *Dynamic Message Signs (NTCIP 1203)* | NTCIP Joint Committee (AASHTO/ITE/NEMA) | https://www.ntcip.org/dynamic-message-signs/ | 01/12/2026 (HTTP 200) | Escopo da norma NTCIP 1203 para monitoramento de falhas de pixel e status de PMV/DMS. |
| 2 | *Environmental Sensor Station (NTCIP 1204)* | NTCIP Joint Committee (AASHTO/ITE/NEMA) | https://www.ntcip.org/environmental-sensor-station/ | 01/12/2026 (HTTP 200) | Escopo da norma NTCIP 1204 para estações meteorológicas rodoviárias (ESS/RWIS), códigos de erro de sensor e sentinelas. |
| 3 | *Closed Circuit Television (NTCIP 1205)* | NTCIP Joint Committee (AASHTO/ITE/NEMA) | https://www.ntcip.org/closed-circuit-television/ | 01/12/2026 (HTTP 200) | Escopo de controle PTZ/lente da NTCIP 1205 e dependência de objetos globais/MIBs específicas para telemetria interna. |
| 4 | *NTCIP Document Numbers and Status* | NTCIP Joint Committee | https://www.ntcip.org/document-numbers-and-status/ | 01/12/2026 (HTTP 200) | Conferência de numeração e versões vigentes das normas NTCIP 1203, 1204 e 1205. |
| 5 | *Traffic Detector Handbook: Third Edition — Volume I (FHWA-HRT-06-108)* | FHWA (Klein, Mills, Gibson, 2006) | https://www.fhwa.dot.gov/publications/research/operations/its/06108/ | 01/12/2026 (HTTP 200) | Tecnologias de detecção de tráfego (laços indutivos e radares micro-ondas) e fatores operacionais/de falha. |
| 6 | *Traffic Detector Handbook: Third Edition — Volume II (FHWA-HRT-06-139)* | FHWA (Klein, Mills, Gibson, 2006) | https://www.fhwa.dot.gov/publications/research/operations/its/06139/ | 01/12/2026 (HTTP 200) | Modos de falha, testes de isolamento/indutância e manutenção de detectores de tráfego em rodovias. |
| 7 | *Road Weather Information Systems (RWIS) / Environmental Sensor Stations (ESS)* | FHWA Office of Operations | https://ops.fhwa.dot.gov/weather/weather_events/rwis_ess.htm | 01/12/2026 (HTTP 200) | Papel operacional das estações meteorológicas rodoviárias e impacto da indisponibilidade em eventos climáticos. |
| 8 | *Rodovias — Concessões e Fiscalização* | ANTT (Gov.br) | https://www.gov.br/antt/pt-br/assuntos/rodovias | 01/12/2026 (HTTP 200) | Enquadramento regulatório de ativos ITS (PMV, CFTV, SAT, Callbox) no Programa de Exploração da Rodovia (PER). |
| 9 | *ISO 13374-1:2003 — Condition monitoring and diagnostics of machines — Part 1: General guidelines* | ISO/TC 108 | https://www.iso.org/standard/21832.html | 01/12/2026 (HTTP 403 via curl; referência catalográfica verificada) | Arquitetura em seis blocos funcionais (DA → DM → SD → HA → PA → AG) que fundamenta a separação entre diagnóstico e priorização. |

---

## 3. Verificação independente das regras de diagnóstico e cenários de limite (#7)

Para testar rigorosamente os requisitos da issue #7 sem aguardar o código final de produção, foi desenvolvido o verificador determinístico em biblioteca padrão Python: [`scripts/verificacao/lorenzo/verificar_diagnostico.py`](../../scripts/verificacao/lorenzo/verificar_diagnostico.py).

### 3.1 Precedência e convenção de fronteiras verificadas (hipótese didática)

> **Declaração explícita:** Os limiares `75,0` e `45,0` e o TTL de `60 min` são **hipóteses didáticas de verificação**, não parâmetros oficiais da Motiva. Caso #5 (Eduardo) e #7 (Lorenzo-Codex) consolidem outros cortes numéricos, a tabela abaixo e o script devem ser ajustados mantendo a mesma estrutura de testes de fronteira.

Ordem estrita de avaliação:
1. **Sentinela de erro de sensor** (`leitura_bruta_sensor` em `{1001, 101}` conforme NTCIP 1204) → `dados_insuficientes` (`qualidade_dado = sentinela_erro`), ação `inspecionar_telemetria`, `requer_confirmacao_humana = True`.
2. **Qualidade declarada ou tipo/domínio inválido** (`qualidade_dado` em `{ausente, incompleta, invalida}`, `indice_saude` nulo/não numérico/fora de `[0, 100]` ou `idade_telemetria_min` nulo/negativo) → `dados_insuficientes`, ação `inspecionar_telemetria`, `requer_confirmacao_humana = True`.
3. **Atualidade expirada (TTL)** (`idade_telemetria_min > 60` ou `qualidade_dado == desatualizada`) → `dados_insuficientes`, ação `inspecionar_telemetria`, `requer_confirmacao_humana = True`.
4. **Sobreposição por falha crítica ativa, indisponibilidade ou divergência funcional severa** (`estado_operacional == indisponivel` ou `falha_critica_ativa == True` ou `mensagem_divergente_comandada == True` ou `alarmes_criticos > 0`) → `critica`, ação `encaminhar_priorizacao_critica`, `requer_confirmacao_humana = True`.
5. **Faixas do índice de saúde (com telemetria válida e atual):**
   - `indice_saude < 45,0` → `critica` (exclusivo em 45,0);
   - `45,0 <= indice_saude < 75,0` ou `estado_operacional == degradado` → `atencao` (inclusivo em 45,0, exclusivo em 75,0);
   - `indice_saude >= 75,0` e `estado_operacional == operacional` → `normal` (inclusivo em 75,0).
6. **Regra anti-contagem de alarmes e prevenção de falso positivo de volume zero:**
   - `alarmes_total` elevado com `alarmes_criticos == 0`, `falha_critica_ativa == False` e `indice_saude >= 75,0` **mantém `normal`** e apenas anota observação para revisão de calibração de alertas.
   - Em SAT, `volume == 0` em janela de baixo fluxo com heartbeat/diagnóstico elétrico OK (`volume_zero_janela_baixo_fluxo == True`) **mantém `normal`** com nota de cruzamento contextual (FHWA Traffic Detector Handbook), sem disparar falso positivo crítico.
7. **Invariante de desacoplamento:** alterar `criticidade` (`baixa` vs. `alta`) mantendo idênticas as variáveis de condição **não pode alterar** `condicao` em #7; `criticidade` é apenas preservada para consumo de #11.

### 3.2 Como reproduzir a conferência

A partir da raiz do repositório (Python 3.10+, sem dependências externas):

```sh
python3 scripts/verificacao/lorenzo/verificar_diagnostico.py
```

Para saída estruturada em JSON:

```sh
python3 scripts/verificacao/lorenzo/verificar_diagnostico.py --json
```

### 3.3 Entradas, resultados esperados e conferência executada (16 casos + 1 invariante)

Todos os registros abaixo são **sintéticos e fictícios** (sem coordenadas reais nem dados da Motiva). Os três casos principais (`C01`–`C03`) e os dois cenários adicionais (`C15`–`C16`) foram alinhados diretamente com Lorenzo-Codex via ORCA (`msg_1170d8a2ccbe`).

| Caso | Ativo sintético | Entradas principais | Condição esperada | Qualidade esperada | Ação diagnóstica esperada | Conf. humana | Resultado observado |
|---|---|---|---|---|---|---|---|
| `C01_normal_cftv_alfa` | `CFTV-SIM-01` (Trecho Alfa) | `op=operacional`, `saude=85.0`, `idade=5m`, `alarmes=1 (0 crit)` | `normal` | `valida` | `monitorar` | Não | **PASS** |
| `C02_atencao_pmv_beta` | `PMV-SIM-01` (Trecho Beta) | `op=degradado`, `saude=62.0`, `idade=10m`, `alarmes=3 (0 crit)` | `atencao` | `valida` | `inspecionar_ou_programar_manutencao` | Não | **PASS** |
| `C03_critica_sat_gama_um_alarme` | `SAT-SIM-01` (Trecho Gama) | `op=indisponivel`, `saude=32.0`, `idade=4m`, `alarmes=1 (1 crit)`, `falha_critica=True` | `critica` | `valida` | `encaminhar_priorizacao_critica` | Sim | **PASS** |
| `C04_dados_insuficientes_zero_alarmes` | `SCA-SIM-01` | `qual=ausente`, `saude=None`, `idade=None`, `alarmes=0` | `dados_insuficientes` | `ausente` | `inspecionar_telemetria` | Sim | **PASS** |
| `C05_telemetria_desatualizada_indice_alto` | `CFTV-SIM-02` | `op=operacional`, `saude=92.0`, `idade=95m (>60m)`, `alarmes=0` | `dados_insuficientes` | `desatualizada` | `inspecionar_telemetria` | Sim | **PASS** |
| `C06_sentinela_ntcip_1204` | `SCA-SIM-02` | `op=operacional`, `saude=88.0`, `leitura_bruta=1001` | `dados_insuficientes` | `sentinela_erro` | `inspecionar_telemetria` | Sim | **PASS** |
| `C07_fronteira_normal_75_00_inclusivo` | `PMV-FRT-01` | `op=operacional`, `saude=75.0`, `idade=60m (=TTL)` | `normal` | `valida` | `monitorar` | Não | **PASS** |
| `C08_fronteira_atencao_74_99` | `PMV-FRT-02` | `op=operacional`, `saude=74.99`, `idade=15m` | `atencao` | `valida` | `inspecionar_ou_programar_manutencao` | Não | **PASS** |
| `C09_fronteira_atencao_45_00_inclusivo` | `SAT-FRT-01` | `op=operacional`, `saude=45.0`, `idade=15m` | `atencao` | `valida` | `inspecionar_ou_programar_manutencao` | Não | **PASS** |
| `C10_fronteira_critica_44_99` | `SAT-FRT-02` | `op=operacional`, `saude=44.99`, `idade=15m` | `critica` | `valida` | `encaminhar_priorizacao_critica` | Sim | **PASS** |
| `C11_adversarial_muitos_alarmes_nao_criticos` | `PMV-ADV-01` | `op=operacional`, `saude=82.0`, `alarmes=28 (0 crit)` | `normal` | `valida` | `monitorar` | Não | **PASS** |
| `C12_adversarial_poucos_alarmes_falha_critica` | `PMV-ADV-02` | `op=operacional`, `saude=78.0`, `alarmes=1`, `falha_critica=True` | `critica` | `valida` | `encaminhar_priorizacao_critica` | Sim | **PASS** |
| `C13_desacoplamento_criticidade_baixa_vs_alta` | `CFTV-DESAC-01` | `op=operacional`, `saude=60.0`, `criticidade=baixa` | `atencao` | `valida` | `inspecionar_ou_programar_manutencao` | Não | **PASS** |
| `C14_entrada_fora_dominio_ou_tipo_invalido` | `SAT-INV-01` | `op=operacional`, `saude="N/A"`, `idade=5m` | `dados_insuficientes` | `invalida` | `inspecionar_telemetria` | Sim | **PASS** |
| `C15_pmv_online_mensagem_divergente` | `PMV-SIM-02` | `op=operacional`, `saude=88.0`, `idade=2m`, `mensagem_divergente=True` (NTCIP 1203) | `critica` | `valida` | `encaminhar_priorizacao_critica` | Sim | **PASS** |
| `C16_sat_volume_zero_trecho_vazio` | `SAT-SIM-02` | `op=operacional`, `saude=84.0`, `idade=3m`, `volume_zero_baixo_fluxo=True` (FHWA TDH) | `normal` | `valida` | `monitorar` | Não | **PASS** |
| `INV01_desacoplamento_criticidade` | `CFTV-DESAC-01/02` | Compara `criticidade=baixa` vs. `alta` com mesma condição | Mesma `condicao=atencao`, criticidades preservadas | `valida` | Igual | Igual | **PASS** |

Saída resumida obtida na execução real em 01/12/2026:
```text
Resumo: 16/16 casos + 1 invariante aprovados (falhas=0).
```

---

## 4. Protocolo de auditoria de fontes e coerência entre frentes (#12)

### 4.1 Critérios objetivos para revisão das PRs de todas as frentes (#2–#11 e #14)

1. **Rastreabilidade de fontes:** cada afirmação técnica relevante possui título, autor/instituição, URL funcional (HTTP 200 ou justificativa de acesso restrito) e data de consulta; nenhuma citação apenas de ferramenta de IA como fonte factual.
2. **Separação epistemológica:** fatos de normas/documentação, hipóteses didáticas (pesos, limiares, TTL), proposta arquitetural futura (Sprint 2) e registros sintéticos estão claramente rotulados.
3. **Ausência de alegações sem lastro ("greenwashing técnico"):** sem promessas de percentual de redução de custos, redução de falhas, economia energética ou acurácia de modelo de ML sem experimento real.
4. **Coerência de contrato entre frentes:**
   - Nomes de campos e unidades em `#4/#6` (Davi) coincidem exatamente com `#5` (Eduardo), `#7` (Lorenzo), `#9` (Guilherme) e `#10` (Gabriel).
   - Os mesmos três (ou mais) ativos sintéticos e o cenário de dado insuficiente são reutilizados ponta a ponta.
   - `indice_saude` não é descrito como probabilidade calibrada de falha; contagem isolada de alarmes não define risco/prioridade.

### 4.2 Achados iniciais no estado atual da `main` e coordenação inter-frentes

- **Estado da `main` verificado em 01/12/2026:** os arquivos de pesquisa `docs/pesquisa/*` e `dados/ativos_simulados.json` ainda não foram integrados na `main` (nenhuma PR aberta no momento desta verificação inicial). A conferência detalhada dos textos e URLs de cada frente será atualizada assim que as PRs de `#2–#11` forem publicadas.
- **Alinhamentos disparados e negociados via ORCA (01/12/2026):**
  - `msg_d156ce523a90` / `msg_0ae0932bd0b8` / `msg_1170d8a2ccbe` ↔ **Lorenzo-Codex (#2, #7, #12):** alinhados os 3 ativos principais (`CFTV-SIM-01` Alfa normal, `PMV-SIM-01` Beta atenção, `SAT-SIM-01` Gama crítica mesmo com 1 alarme), incluídos os testes de fronteira `C15` (PMV online com mensagem divergente) e `C16` (SAT volume zero em trecho vazio) e confirmado escopo exclusivo sem sobreposição (`docs/verificacao/lorenzo.md` e `scripts/verificacao/lorenzo/`).
  - `msg_0625cc38718f` → **Davi-Codex (#4, #6, #13):** alinhamento de nomes/unidades em `dados/dicionario.csv`, representação de dado ausente/expirado e ativos sintéticos de `dados/ativos_simulados.json`.
  - `msg_ba32e32579c2` → **Eduardo-Codex (#5, #8, #11):** alinhamento do retorno de `indice_saude` com dado ausente, faixas 0–100 sem dupla contagem de evidência e regra anti-contagem de alarmes.
  - `msg_1905a96cce7e` → **Guilherme-Codex (#9):** separação de validação de qualidade/atualidade antes do diagnóstico e priorização (ISO 13374-1).
  - `msg_11d3694930fa` → **Gabriel-Codex (#10/#14):** exibição de `dados_insuficientes`, motivos e confirmação humana no painel, além da revisão de fontes #12.

---

## 5. Limitações e pendências reais

1. **Limiares provisórios:** os cortes `75,0` / `45,0` e `TTL = 60 min` são hipóteses didáticas para validar fronteiras e precedência; exigem reconciliação final com as escolhas de Eduardo (#5) e Lorenzo-Codex (#7).
2. **Sem dados reais da Motiva:** todos os 14 casos de teste são sintéticos e não validam estatisticamente taxas reais de falha em campo.
3. **ISO 13374-1 (HTTP 403 em cliente automatizado):** o portal da ISO bloqueou requisição direta via `curl`; o título e os seis blocos OSA-CBM foram conferidos na literatura técnica secundária e devem ser verificados manualmente em navegador caso o grupo cite cláusulas específicas.
4. **Auditoria de #2–#11 pendente de PRs:** a revisão final de links e consistência cruzada (#12) depende da publicação dos rascunhos/PRs das demais frentes.
5. **Revisão humana:** este documento registra verificação técnica automatizada/documental e não substitui revisão nem aprovação pessoal dos integrantes do grupo.
