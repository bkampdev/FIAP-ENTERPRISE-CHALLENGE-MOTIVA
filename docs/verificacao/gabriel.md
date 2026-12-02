# Verificação Independente e Contribuição Complementar — Frente Gabriel (#3, #10, #14)

- **Frente verificada:** Gabriel Gonzales (`@ItsTheContext`), **RM574746** (confirmado nos quatro repositórios anteriores da equipe: PBL Fases 1–3 e Global Solution 2026.2; divergência pontual em anotação local `INFOS GRUPO` não deve sobrescrever `RM574746` sem comprovação oficial no portal FIAP ON).
- **Issues vinculadas:** `#3` (manutenção corretiva, preventiva e preditiva), `#10` (painel operacional e papel da computação/IA) e `#14` (consolidação do `README.md` central).
- **Escopo deste documento:** verificação técnica independente, pesquisa normativa complementar, casos de fronteira reproduzíveis e auditoria objetiva pré-integração. Este arquivo **não substitui** os artefatos de produção (`docs/pesquisa/manutencao.md`, `docs/pesquisa/painel_ia.md` e `README.md`) nem representa aprovação pessoal do aluno ou validação com dados reais da Motiva.
- **Script de reprodução:** [`scripts/verificacao/gabriel/verificar_frente_gabriel.py`](../../scripts/verificacao/gabriel/verificar_frente_gabriel.py) (Python 3, apenas biblioteca padrão).

---

## 1. Verificação Independente da Issue #3 — Manutenção Corretiva, Preventiva e Preditiva

### 1.1 Refinamento terminológico com fontes primárias
Uma armadilha frequente em propostas acadêmicas de monitoramento é chamar qualquer alerta baseado em limiar de "manutenção preditiva". A consulta independente às normas internacionais e guias rodoviários sustenta três critérios que a entrega de `#3` deve manter rigorosamente:

1. **Distinção entre monitoramento de condição (CBM) e "preditiva" (ISO 13372:2012):** a norma *ISO 13372:2012 — Condition monitoring and diagnostics of machines — Vocabulary* (ISO/TC 108/SC 5) padroniza *condition-based maintenance (CBM)* como manutenção governada por programas de monitoramento de condição e trata o rótulo genérico "predictive maintenance" como depreciado/ambíguo quando misturado com detecção simples de estado. No contexto do CMA da Sprint 1, classificar um ativo por índice de saúde ($H$) e limiares é **diagnóstico de condição (CBM/monitoramento)**, não prognóstico validado.
2. **Separação funcional em seis blocos (ISO 13374-1:2003 e 13374-4):** a arquitetura de referência de processamento de dados de condição separa explicitamente: (1) *Data Acquisition (DA)*, (2) *Data Manipulation (DM)*, (3) *State Detection (SD)*, (4) *Health Assessment (HA)*, (5) *Prognostic Assessment (PA)* e (6) *Advisory Generation (AD)*. A Sprint 1 especifica DA→DM→SD→HA→AD com regras determinísticas e ilustra PA de forma estritamente didática (tendência linear simples em 3 pontos do PMV, sem calibração de tempo até a falha).
3. **Aplicação a ativos ITS rodoviários (FHWA-HOP-20-047):** o primer *Applying Transportation Asset Management to Intelligent Transportation Systems Assets* (FHWA, 2020) destaca que ativos tecnológicos de rodovias (CFTV, PMV/DMS, SAT/sensores) diferem de ativos civis por ciclo de vida curto, dependência de comunicação/energia e necessidade de combinar manutenção por intervalo (preventiva) com acompanhamento de disponibilidade e índice de saúde (baseado em condição).

### 1.2 Matriz de verificação: o que é diagnóstico, tendência e previsão

| Dimensão | Pergunta respondida | Entrada mínima no contrato CMA | Pode afirmar na Sprint 1? | Erro a evitar em `#3` / `#14` |
|---|---|---|---|---|
| **Diagnóstico atual** | Qual a condição do ativo na janela encerrada? | 1 janela completa (10/10 válidas) e atual ($\text{idade} \le 60$ min) | Sim (hipótese didática determinística) | Tratar falta de telemetria ou zero alarmes como ativo saudável |
| **Tendência observada** | O índice está piorando ao longo de janelas consecutivas? | Série temporal ordenada (ex.: 3 janelas do PMV: $94 \to 86 \to 76$) | Sim, como sinal descritivo com lacunas explícitas | Interpolar sobre lacunas de coleta ou confundir inclinação com causa raiz |
| **Previsão / Prognóstico** | Qual a probabilidade de falha ou vida útil restante (RUL)? | Histórico real rotulado de falhas + validação estatística fora da amostra | **Não** (apenas projeção didática sem calibração) | Prometer data exata de quebra, % de redução de custos ou acurácia sem base real Motiva |

### 1.3 Achado de verificação de links em `#3`
Ao testar URLs candidatas do guia *DOE/FEMP Operations & Maintenance Best Practices Guide (Release 3.0)*, a URL legada frequentemente reproduzida na web (`https://www.energy.gov/sites/prod/files/2013/10/f3/omguide_complete.pdf`) retornou **HTTP 404** em `01/12/2026`, e `https://ops.fhwa.dot.gov/publications/tmc_maint/index.htm` retornou página de erro (`FHWA Operations Error Feedback`). Recomenda-se que `#3` e `#12` validem o conteúdo real (não apenas código HTTP) de toda URL antes de consolidar no `README.md`.

---

## 2. Verificação Independente da Issue #10 — Painel Operacional e Papel da Computação/IA

### 2.1 Contrato compartilhado verificado e casos de fronteira
Com base no contrato negociado entre as frentes (`Davi`, `Eduardo`, `Guilherme` e `Gabriel`), a fórmula do índice de saúde é:

$$H = 100 - 0{,}6 \times \left(100 \times \frac{\text{indisponibilidade\_min}}{60}\right) - 0{,}4 \times \left(100 \times \frac{\text{verificacoes\_falhas}}{\text{verificacoes\_validas}}\right)$$

**Pré-condições obrigatórias de validade:** cobertura integral (`verificacoes_validas == verificacoes_previstas == 10`), campos numéricos presentes no domínio válido ($0 \le \text{indisponibilidade\_min} \le 60$; $0 \le \text{verificacoes\_falhas} \le \text{verificacoes\_validas}$) e atualidade da janela ($\text{idade} = \text{avaliado\_em} - \text{fim\_janela} \le 60$ min).

**Limiares verificados:** $H \ge 80$ (`normal`), $50 \le H < 80$ (`atencao`), $H < 50$ (`critica`). Confirmação operacional independente de falha funcional impõe `critica` mesmo sem índice numérico (e também sobrepõe `normal` quando a telemetria contradiz falha confirmada em campo).

| # | Cenário | Ativo | Entradas (`indisp_min`, `falhas/validas/prev`, `idade_min`, `conf_indep`) | $H$ esperado | Qualidade | Condição | Exibição no comparativo do painel |
|---|---|---|---|---:|---|---|---|
| 1 | Contrato nominal | `CFTV-SIM-01` | `0`, `0/10/10`, `5 min`, `não` | `100,00` | `valida` | `normal` | `100.00` |
| 2 | Contrato atenção | `PMV-SIM-01` | `12`, `3/10/10`, `5 min`, `não` | `76,00` | `valida` | `atencao` | `76.00` |
| 3 | Contrato crítica | `SAT-SIM-01` | `54`, `9/10/10`, `5 min`, `não` | `10,00` | `valida` | `critica` | `10.00` |
| 4 | Fronteira exata 80 | `TEST-B80` | `12`, `2/10/10`, `10 min`, `não` | `80,00` | `valida` | `normal` | `80.00` |
| 5 | Abaixo de 80 | `TEST-B79` | `9`, `3/10/10`, `10 min`, `não` | `79,00` | `valida` | `atencao` | `79.00` |
| 6 | Fronteira exata 50 | `TEST-B50` | `30`, `5/10/10`, `10 min`, `não` | `50,00` | `valida` | `atencao` | `50.00` |
| 7 | Abaixo de 50 | `TEST-B49` | `31`, `5/10/10`, `10 min`, `não` | `49,00` | `valida` | `critica` | `49.00` |
| 8 | Sem telemetria (11:00) | `PMV-SIM-01` | `vazio`, `0/10`, `5 min`, `não` (hist. `76` às 10:00) | `None` | `insuficiente` | `indeterminada` | `Sem índice` |
| 9 | Cobertura parcial | `TEST-COV8` | `0`, `0/8/10`, `10 min`, `não` | `None` | `insuficiente` | `indeterminada` | `Sem índice` |
| 10 | Limite atualidade 60 min | `TEST-AGE60` | `0`, `0/10/10`, `60 min`, `não` | `100,00` | `valida` | `normal` | `100.00` |
| 11 | Janela expirada 61 min | `TEST-AGE61` | `0`, `0/10/10`, `61 min`, `não` (hist. `100` às 10:00) | `None` | `insuficiente` | `indeterminada` | `Sem índice` |
| 12 | Confirmação sem telemetria | `SAT-SIM-01-CONF` | `vazio`, `0/10`, `5 min`, `sim` | `None` | `insuficiente` | `critica` | `Sem índice (crítica por confirmação independente)` |
| 13 | Telemetria OK + falha confirmada | `CFTV-SIM-01-CONF` | `0`, `0/10/10`, `5 min`, `sim` | `100,00` | `valida` | `critica` | `100.00 (sobreposto: crítica por confirmação independente)` |

> **Achado de fronteira (cenário 13):** a enumeração exaustiva da tabela-verdade revelou um caso não trivial: um ativo com ping/telemetria 10/10 (`H=100`) pode ter falha funcional confirmada em campo (por exemplo, câmera CFTV fisicamente obstruída ou PMV exibindo texto corrompido). O painel deve preservar o $H$ calculado como evidência de telemetria, mas impor `condição = crítica` com alerta de divergência e exigência de verificação humana.

### 2.2 Verificação da tendência linear simples no PMV (Aprofundamento F3-B)
Para a série de três janelas consecutivas do `PMV-SIM-01` ($t \in \{1, 2, 3\}$ correspondendo a 08:00, 09:00 e 10:00; $H \in \{94, 86, 76\}$):

- Médias: $\bar{t} = 2{,}0$, $\bar{H} = 256 / 3 \approx 85{,}3333$.
- Inclinação MQO: $b = \frac{(-1)(8{,}6667) + 0 + (1)(-9{,}3333)}{1 + 0 + 1} = \frac{-18}{2} = -9{,}00\text{ pontos/h}$.
- Intercepto: $a = 85{,}3333 - (-9{,}00)(2) = 103{,}3333$.
- Projeção didática para $t = 4$ (11:00, caso a tendência linear se mantivesse): $\hat{H}(4) = 103{,}3333 - 9{,}00 \times 4 = 67{,}33$.
- Ajuste aparente: $SS_{tot} = 162{,}6667$, $SS_{res} = 0{,}6667$, $R^2 = 0{,}9959$.

**Limitação estatística crítica para o painel (`#10`) e `#8`:** com $n = 3$ pontos, há apenas $n - 2 = 1$ grau de liberdade; um $R^2$ alto ($0{,}9959$) **não valida** poder preditivo nem autoriza extrapolação de múltiplos passos. Além disso, como às 11:00 o `PMV-SIM-01` apresenta lacuna real de telemetria (`0/10` válidas), o gráfico de tendências deve exibir a lacuna sem interpolação e jamais substituir o valor ausente das 11:00 pela projeção didática `67,33`.

### 2.3 Tabela-verdade combinacional ($2^3 = 8$ estados) e prevenção de confusão visual
Aplicando verificação combinacional exaustiva às entradas binárias `(completo, atual, confirmacao_falha_independente)`:

| Completo (`10/10` + domínios) | Atual ($\text{idade} \le 60$ min) | Confirmação independente de falha | Estado resultante no painel | Permite exibir `normal`? |
|:---:|:---:|:---:|---|:---:|
| 0 | 0 | 0 | `indeterminada_sem_H` | Não |
| 0 | 0 | 1 | `critica_sem_H` | Não |
| 0 | 1 | 0 | `indeterminada_sem_H` | Não |
| 0 | 1 | 1 | `critica_sem_H` | Não |
| 1 | 0 | 0 | `indeterminada_sem_H` | Não |
| 1 | 0 | 1 | `critica_sem_H` | Não |
| 1 | 1 | 0 | `avaliavel_por_H` | Sim (se $H \ge 80$) |
| 1 | 1 | 1 | `critica_por_confirmacao_com_H_registrado` | Não |

**Quatro riscos de confusão entre histórico datado e leitura atual (alinhados com o par `gabriel-codex`):**
1. **Carry-forward no comparativo:** nunca plotar o último $H$ histórico (`76` às 10:00) como barra do corte atual (11:00); exibir `Sem índice` no corte vigente e manter `76 (10:00, idade X min)` apenas em coluna/anotação separada.
2. **Interpolação na série temporal:** nunca ligar 10:00 a 12:00 atravessando a lacuna das 11:00; quebrar a linha e exibir marcador textual/geométrico de ausência.
3. **Filtros e ordenação com `H = None`:** `indeterminada` deve ser opção explícita de filtro e permanecer acima de `atencao`/`normal` na ordenação de atenção operacional (no corte das 11:00: `SAT-SIM-01` → `PMV-SIM-01 [indeterminada]` → `CFTV-SIM-01`), impedindo que ativos sem telemetria desapareçam no final da lista.
4. **Fronteira de atualidade e fusos:** usar RFC 3339 com offset explícito (ex.: `-03:00`) e exibir `idade_min` para diferenciar janela válida (`60 min`) de expirada (`61 min`).

### 2.4 Acessibilidade, localização fictícia e governança de IA
- **Acessibilidade visual (WCAG 2.2 SC 1.4.1 e 1.4.11):** cor nunca pode ser o único canal de informação. Cada estado (`normal`, `atencao`, `critica`, `indeterminada`) deve combinar rótulo textual por extenso, ícone/forma distinta e contraste não textual mínimo de 3:1, evitando esconder incerteza atrás de um semáforo verde/amarelo/vermelho.
- **Localização demonstrativa:** esquema linear fictício da rodovia `SIM-01` (`Trecho Alfa km 12`, `Trecho Beta km 28`, `Trecho Gama km 43`), sem latitude/longitude real nem infraestrutura sensível.
- **Papel da computação e da IA (NIST AI RMF 1.0 — NIST AI 100-1):**
  - *Base determinística e estruturas de dados:* dicionários/tabelas hash sustentam consulta $O(1)$ por `ativo_id` no painel; ordenação explícita por condição/prioridade sustenta a fila operacional.
  - *Por que $H$ não é probabilidade de falha:* um índice determinístico ponderado (0–100) expressa degradação observada sob pesos didáticos, não $P(\text{falha} \mid X)$. Uma evolução futura com modelos probabilísticos supervisionados (como regressão logística com função sigmoide e entropia cruzada) exigiria base histórica real rotulada, validação cruzada, interpretação de odds ratios ($\exp(b_j)$) e escolha de ponto de corte sensível ao custo assimétrico de falsos negativos em ativos críticos.
  - *Supervisão humana (Human-in-the-Loop):* conforme NIST AI 100-1 (`GOVERN`, `MAP`, `MEASURE`, `MANAGE`), toda recomendação exibida no painel exige explicabilidade (regra/versão, evidências `evento_id`, janela e qualidade) e registro de decisão humana (aceitar, ajustar ou rejeitar com justificativa), mitigando viés de automação.

---

## 3. Verificação Independente da Issue #14 — Auditoria Pré-Integração do `README.md`

A execução de `scripts/verificacao/gabriel/verificar_frente_gabriel.py` sobre o `README.md` atual da branch base (commit `5242da8`, antes da integração das PRs das cinco frentes) produziu o seguinte diagnóstico objetivo:

| Critério `#14` | Estado atual (pré-integração) | Ação necessária na consolidação final |
|---|---|---|
| 1. Nome da equipe (`Equipe CMA`) e 5 RMs (`RM574746` confirmado) | Estrutura presente; RM confirmado | Confirmar nome da equipe e regularização no portal em `#15` |
| 2. Problema e contexto Motiva | Resumo inicial presente | Consolidar contexto completo de `#2`/`#3` |
| 3. Resultados das três frentes + aprofundamentos (`F1-A`, `F2-A/C`, `F3-A/C`, `F3-B`) | **Pendente** (9 marcadores de rascunho) | Incorporar conteúdo substantivo (não só links) após merge das frentes |
| 4. Dados e indicadores | **Pendente** | Incorporar dicionário, fórmula $H$ e os 3 ativos (`100`/`76`/`10`) + caso `11:00` |
| 5. Diagrama de arquitetura incorporado como imagem | **Ausente** (`false`) | Incorporar `docs/diagramas/arquitetura-cma.svg` (e manter `.png` conforme `#9`) |
| 6. Diagnóstico, classificação e priorização | **Pendente** | Incorporar regras de `#7` e matriz/desempates de `#11` |
| 7. Painel operacional | **Pendente** | Incorporar especificação de `#10` com 3 visualizações, filtros e `indeterminada` |
| 8. Análise computacional e IA | **Pendente** | Incorporar limites de IA, supervisão humana e papel das estruturas |
| 9. Plano da Sprint 02 | **Pendente** | Incorporar funcionalidades, sequência e tecnologias justificadas de `#15` |
| Links relativos internos e ausência de GPS real | `0` links quebrados; `0` menções a lat/lon | Reexecutar auditoria após consolidação final |

> **Alerta de nomenclatura para `#10` / `#14`:** a issue `#10` especifica `docs/pesquisa/painel_ia.md` (com underscore), enquanto na troca de alinhamento o par mencionou `painel-ia.md` (com hífen). Recomenda-se padronizar o caminho exato antes do merge para evitar links quebrados no `README.md`.

---

## 4. Como Reproduzir a Verificação

Na raiz do repositório, execute:

```sh
python3 scripts/verificacao/gabriel/verificar_frente_gabriel.py
```

**Resultado observado nesta verificação (01/12/2026):**
- Bloco 1: `13` cenários avaliados (`CFTV-SIM-01=100`, `PMV-SIM-01=76`, `SAT-SIM-01=10` + 10 fronteiras/exceções), `todos_assertions_ok: true`.
- Bloco 2: regressão linear simples no PMV confirmada (`b = -9.0`, `a = 103.3333`, `previsao_didatica = 67.33`, `r2 = 0.9959`, `graus_liberdade = 1`).
- Bloco 3: `8` combinações da tabela-verdade verificadas sem nenhum falso `normal`; ordenação segura no corte das 11:00 = `["SAT-SIM-01", "PMV-SIM-01", "CFTV-SIM-01"]`.
- Bloco 4: auditoria do `README.md` executada com identificação objetiva de `RM574746`, ausência temporária da imagem de arquitetura e `9` marcadores de pendência pré-integração.

---

## 5. Fontes Primárias Verificadas

| Título | Instituição / Autor | Identificador / URL | Consulta | Status verificado | Afirmação sustentada |
|---|---|---|---|---|---|
| *Artificial Intelligence Risk Management Framework (AI RMF 1.0)* (`NIST AI 100-1`) | NIST (EUA) | `https://doi.org/10.6028/NIST.AI.100-1` (resolve para `nvlpubs.nist.gov/.../NIST.AI.100-1.pdf`) | 01/12/2026 | HTTP 200 (PDF oficial) | Governança (`GOVERN/MAP/MEASURE/MANAGE`), explicabilidade, supervisão humana e mitigação de viés de automação |
| *Understanding Success Criterion 1.4.1: Use of Color* (WCAG 2.2) | W3C WAI | `https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html` | 01/12/2026 | HTTP 200 (título verificado) | Proibição de usar cor como único meio visual para estado/incerteza no painel |
| *Understanding Success Criterion 1.4.11: Non-text Contrast* (WCAG 2.2) | W3C WAI | `https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html` | 01/12/2026 | HTTP 200 (título verificado) | Contraste mínimo 3:1 para componentes gráficos e marcadores de estado/lacuna |
| *Applying Transportation Asset Management to Intelligent Transportation Systems Assets: A Primer* (`FHWA-HOP-20-047`) | FHWA — U.S. DOT | `https://ops.fhwa.dot.gov/publications/fhwahop20047/index.htm` | 01/12/2026 | HTTP 200 (página e PDF 5,2 MB) | Gestão de ativos ITS (CFTV, DMS/PMV, sensores), manutenção baseada em condição vs intervalo e disponibilidade/saúde |
| *ISO 13372:2012 — Condition monitoring and diagnostics of machines — Vocabulary* | ISO (ISO/TC 108/SC 5) | Norma ISO 13372:2012 (resumo público verificado via pesquisa; texto integral sob licença ISO) | 01/12/2026 | Norma oficial (acesso web ISO protegido por anti-bot/paywall) | Padronização de *condition-based maintenance (CBM)* e cautela sobre o termo "predictive maintenance" |
| *ISO 13374-1:2003 / 13374-4 — Data processing, communication and presentation* | ISO (ISO/TC 108/SC 5) | Série ISO 13374 (Partes 1–4; resumo público verificado via pesquisa) | 01/12/2026 | Norma oficial (acesso web ISO protegido por anti-bot/paywall) | Arquitetura de seis blocos (DA, DM, SD, HA, PA, AD) separando detecção/diagnóstico de prognóstico e apresentação |

---

## 6. Limitações e Pendências Reais

1. **Dados 100% sintéticos:** nenhum dado operacional real da Motiva foi utilizado; pesos (`0,6`/`0,4`), janela (`60 min`), cobertura (`10/10`) e limiares (`80`/`50`) são hipóteses didáticas da equipe.
2. **Revisão pós-integração pendente:** a auditoria do Bloco 4 deverá ser reexecutada assim que os artefatos de `#2`–`#15` e o `README.md` consolidado do par (`gabriel-codex`) forem publicados para conferência final de números, links e imagem renderizada.
3. **Alinhamento de priorização (`#11`):** a matriz completa de 4 ações e critérios de desempate ainda estava em fechamento entre Eduardo e Lorenzo no momento desta verificação inicial; o script verifica condição e ordenação segura do painel e será atualizado se a matriz final introduzir campos adicionais de justificativa.
4. **Sem aprovação pessoal humana:** este registro documenta verificação técnica reproduzível e não substitui revisão pessoal dos alunos nem confirmação de envio/Pitch no portal FIAP ON (`#15`).
