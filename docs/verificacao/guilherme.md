# Verificação Independente e Contribuição Complementar — Issues #1, #9 e #15

**Frente verificada:** Guilherme Cardoso Bremenkamp (`@bkampdev`) — Escopo e rastreabilidade (#1), Arquitetura e fluxo de informações (#9), Plano da Sprint 02 e conferência do pacote/portal (#15).  
**Natureza deste artefato:** verificação técnica independente e reproduzível. Este documento **não** edita os arquivos de produção da frente (`docs/escopo.md`, `docs/plano-trabalho.md`, `docs/pesquisa/arquitetura.md`, `docs/diagramas/*`, `docs/plano-sprint-2.md`, `docs/checklist_entrega.md`, `repositorio_github.txt`), **não** substitui a revisão pessoal humana do aluno e **não** comprova envio no portal FIAP ON nem realização de Pitch presencial.

---

## 1. Auditoria do Escopo, Três Frentes e Matriz dos Nove Requisitos (#1)

### 1.1 Verificação contra o enunciado oficial da Sprint 1

A Sprint 1 do Enterprise Challenge (Motiva + FIAP) é **documental e de pesquisa**, com entregável acadêmico restrito a um arquivo `.TXT` contendo exclusivamente a URL do repositório GitHub, cujo `README.md` atua como documento central. Não são exigidos código funcional, site, vídeo nem PDF (exigências de outras atividades como PBL e Global Solution não devem ser importadas para esta Sprint).

| Item obrigatório no `README.md` | Frentes / Aprofundamentos vinculados | Issues responsáveis | Estado observado no `main` (01/12/2026) | Risco / desafio identificado |
|---|---|---|---|---|
| 1. Nome da equipe e RMs dos integrantes | Organização | #1, #14, #15 | **Estruturalmente presente** (5 nomes, RMs e handles conferidos); nome "Equipe CMA" ainda marcado como provisório | Confirmar nome definitivo em #1 e regularizar Grupo 16 no FIAP ON (#15) |
| 2. Descrição do problema e contexto | Frente 1 (geral) | #2, #3, #14 | Resumo inicial presente; pesquisa detalhada pendente de integração | Evitar alegações de acesso a dados reais da Motiva ou ganhos percentuais sem fonte |
| 3. Resultados das três frentes e aprofundamentos escolhidos | Frente 1 (**A**), Frente 2 (**A** e **C**), Frente 3 (**A**, **B** e **C** — F3-B adotada) | #1–#11, #14 | Aprofundamentos definidos; conteúdo das pesquisas em consolidação | O enunciado exige `>= 1` opção por frente; manter claro que escolhas adicionais (2C, 3A+3B+3C) são expansão controlada e não dispensam os temas gerais |
| 4. Definição de dados e indicadores | Frente 2 (geral + A + C) | #4, #5, #6, #14 | Marcado como "A definir e justificar" no `main` | Alinhar formato do cadastro (`ativos_simulados.json` na issue #6 vs. `ativos_simulados.csv` no contrato v0.1 do Davi) |
| 5. Diagrama da arquitetura do CMA | Frente 3 (geral + C) | #9, #14 | Marcado como "A produzir na issue #9"; `docs/diagramas/` sem `.svg`/`.png` no `main` | O enunciado exige **imagem no repositório referenciada no README**; Mermaid textual isolado não satisfaz o critério |
| 6. Regras de diagnóstico, classificação e priorização | Frente 2 (geral) + Frente 3 (A) | #7, #11, #14 | Marcado como "A definir em #7/#11" no `main` | Preservar separação estrita entre índice de saúde, condição, qualidade do dado, criticidade e prioridade |
| 7. Funcionalidades e visualizações do painel operacional | Frente 3 (geral) | #10, #14 | Marcado como "A proposta #10 deverá incluir..." | Garantir cobertura das 3 visualizações obrigatórias (tendências, comparação de índices, localização demonstrativa) sem prometer painel implementado na Sprint 1 |
| 8. Papel da análise computacional e IA | Frente 2 + Frente 3 | #10, #14 | Marcado como "A detalhar em #10" | Explicitar regras determinísticas como núcleo auditável e IA como apoio com supervisão humana; sem promessa de agente autônomo |
| 9. Plano para a Sprint 02 | Planejamento futuro | #15, #14 | Rascunho curto em `docs/plano-sprint-2.md` | Detalhar funcionalidades, sequência, dependências, critérios de aceite e tecnologias justificadas sem prometer integrações privadas com sistemas da Motiva |

### 1.2 Recorte de equipamentos e alinhamento entre frentes

Por coordenação direta via ORCA, confirmou-se convergência entre as frentes sobre o recorte mínimo de três equipamentos da **Frente 1 A** e os três ativos sintéticos da **Frente 2 / 3**:
- **CFTV** (`CFTV-SIM-01`, trecho simulado Alfa km 12, criticidade `media`)
- **PMV** (`PMV-SIM-01`, trecho simulado Beta km 28, criticidade `alta`)
- **SAT** (`SAT-SIM-01`, trecho simulado Gama km 43, criticidade `alta`)

Todos utilizam referência linear fictícia (`Rodovia SIM-01` + quilômetro), sem coordenadas GPS reais de infraestrutura sensível.

---

## 2. Verificação Independente da Arquitetura e Fluxos (#9)

### 2.1 Camadas mínimas exigidas e pontos críticos desafiados

A partir da análise dos critérios da issue #9 e das referências de sistemas inteligentes de transporte (FHWA ARC-IT, pacote *Maintenance and Construction* — MC09/MC10) e gestão de ativos (ISO 55000:2024; ABNT NBR 5462), a arquitetura do CMA deve decompor explicitamente **7 responsabilidades distintas**:

1. **Aquisição / Importação (Sprint 2 inicial via arquivos sintéticos):** ingestão de cadastro e histórico sem pressupor integração direta a sistemas internos da Motiva.
2. **Validação Estrutural, Temporal e Deduplicação:** verificação de domínio (`0 <= indisponibilidade_min <= 60`, `0 <= verificacoes_falhas <= verificacoes_validas <= verificacoes_previstas`), normalização de `data_hora` em RFC 3339 com offset/UTC, identidade da janela (`ativo_id + data_hora` para janela de 60 min) e deduplicação por `evento_id`.
3. **Armazenamento e Histórico Auditável:** separação entre cadastro estável do ativo e série temporal de eventos (`telemetria`, `alarme`, `manutencao`, `inspecao_funcional`), preservando imutabilidade do histórico.
4. **Gate Explícito de Qualidade de Dado (bifurcação obrigatória no diagrama):**
   - `qualidade_dado == "valida"` (campos essenciais completos e idade `<= 60 min`): segue para cálculo de índice (0–100), análise de tendência (`>= 3` janelas válidas consecutivas) e diagnóstico.
   - `qualidade_dado in {"incompleta", "desatualizada", "sem_dados"}`: **bloqueia** o cálculo de índice (`indice_saude = null`), atribui `condicao = "indeterminada"` (preservando `ultima_condicao_valida` e seu timestamp em campo separado) e encaminha diretamente à priorização para inspeção de telemetria/comunicação — garantindo que ausência de dado ou zero alarmes **nunca** resulte em ativo saudável.
   - **Prevalência de evidência funcional direta:** conforme regra negociada com a frente de diagnóstico (#7), se uma inspeção/teste funcional atual confirmar perda da função ou saída severamente incorreta, a condição resulta em `critica` mesmo com `indice_saude = null`, distinguindo **falha funcional confirmada** de **perda isolada de comunicação**.
5. **Cálculo de Indicadores e Tendências:** aplicação determinística da fórmula de saúde (0–100) sobre valores não arredondados para evitar promoção indevida nas fronteiras (`>= 80` normal; `[50, 80)` atenção; `< 50` crítica), mantendo pesos e limiares rotulados como **hipóteses didáticas da equipe**.
6. **Diagnóstico e Priorização Separados:** classificação de condição separada da política de ordenação/ação (`monitorar`, `inspecionar`, `programar_manutencao`, `priorizar_atendimento`), combinando condição + risco qualitativo + criticidade operacional sem usar contagem bruta de alarmes como sinônimo de risco.
7. **Apresentação no Painel e Confirmação Humana Imutável:** exibição de gráficos de tendências, comparação de índices, localização demonstrativa, justificativa textual da recomendação e registro *append-only* da decisão humana (`pendente` / `confirmada` / `ajustada` / `descartada`) sem sobrescrever a recomendação gerada pelo motor.

### 2.2 Divergências de contrato e caminhos detectadas

Durante o cruzamento independente entre `issues.json`, `contrato-davi-proposta.md` e a proposta preliminar de #9, foram identificadas duas divergências concretas que foram reportadas via ORCA ao par da frente:

1. **Nomenclatura dos artefatos de diagrama (#9 vs. #14):** a issue #9 lista `docs/diagramas/arquitetura.{mmd,svg,png}`, enquanto a proposta preliminar do par citou `docs/diagramas/arquitetura-cma.{drawio,svg,png}`. Recomenda-se padronizar um único conjunto de nomes antes da consolidação em #14 e manter fonte textual versionável (`.mmd` ou `.svg` vetorial com exportação reproduzível para `.png` com largura `>= 1000 px`).
2. **Formato do arquivo de cadastro (#6 vs. contrato v0.1):** a issue #6 cita `dados/ativos_simulados.json`, enquanto o contrato v0.1 do Davi propôs `ativos_simulados.csv` (ambas as entradas em CSV). A arquitetura (#9) e a documentação de dados (#4/#6) precisam refletir exatamente o mesmo formato escolhido.
3. **Campos mínimos de rastreabilidade por execução:** além de `ativo_id`, `evento_id`, horário, qualidade, condição, risco, criticidade, prioridade e motivo, a trilha precisa registrar explicitamente `janela_referencia` (RFC 3339 + duração 60 min), `evento_ids` agregados (para janela atual e tendência multi-janela), `versao_regras` (versionando fórmula, diagnóstico e priorização) e `confirmacao_humana` como evento separado e imutável.

### 2.3 Matriz reproduzível de 10 cenários de limite e fronteira

Os 10 cenários abaixo são executados de forma determinística pelo script [`scripts/verificacao/guilherme/verificar_entregas_guilherme.py`](../../scripts/verificacao/guilherme/verificar_entregas_guilherme.py) (`versao_regras = verif-indep-0.3`), alinhado aos pesos **60/40** (indisponibilidade/falhas) e à política de ausência de dados negociados na matriz final da PR #22 (`msg_e87fdc2422a1`), sem substituir a documentação normativa das issues #5, #7 e #11:

| ID | Cenário / Fronteira testada | Entrada resumida | Saída esperada | Invariante arquitetural verificada |
|---|---|---|---|---|
| `SIM-01` | Nominal (`CFTV-SIM-01`, criticidade média) | `0/0/10/10`, `operante`, idade `60 min` | `qualidade=valida`, `indice=100.0`, `condicao=normal`, `acao=monitorar` | Fluxo nominal completo com trilha rastreável |
| `SIM-02` | Atenção (`PMV-SIM-01`, criticidade alta) | `12/3/10/10`, `degradado`, idade `60 min` | `qualidade=valida`, `indice=76.0` (60/40), `condicao=atencao`, `acao=programar_manutencao` | Separação entre degradação moderada e criticidade alta |
| `SIM-03` | Crítico com apenas 1 alarme (`SAT-SIM-01`) | `54/9/10/10`, `indisponivel` + 1 evento `alarme` | `qualidade=valida`, `indice=10.0`, `condicao=critica`, `acao=priorizar_atendimento` | Prioridade não depende de grande volume de alarmes |
| `SIM-04` | Ausência total de telemetria e 0 alarmes (`PMV-SIM-01`) | `eventos = []` | `qualidade=sem_dados`, `indice=null`, `condicao=indeterminada`, `prioridade=P3`, `acao=inspecionar`, `aviso_central=True` | Zero alarmes + ausência de dado **nunca** vira saudável; em criticidade alta aciona `P3 inspecionar` + aviso à central |
| `SIM-05` | Janela lacunar / incompleta (`PMV-SIM-01`) | `indisponibilidade=null`, `validas=null` | `qualidade=incompleta`, `indice=null`, `condicao=indeterminada`, `acao=inspecionar` | Gate de qualidade bloqueia índice sintético fictício |
| `SIM-06` | Telemetria desatualizada (`> 60 min`, idade `61 min`) | `0/0/10/10` com timestamp `13:59Z` (ref. `15:00Z`) | `qualidade=desatualizada`, `indice=null`, `condicao=indeterminada`, `acao=inspecionar` | Corte temporal estrito de 60 min impede falsos saudáveis antigos |
| `SIM-07` | Desempate por criticidade (`PMV` alta vs. `CFTV` média) | Ambos `12/3/10/10` (`indice=76.0`, `atencao`) | `rank(PMV)=3 < rank(CFTV)=4`; `programar_manutencao` vs. `inspecionar` | Condição e criticidade atuam como dimensões independentes |
| `SIM-08` | Deduplicação + domínio inválido (`CFTV-SIM-01`) | `EV-DUP` repetido + `EV-BAD` (`falhas=9 > validas=8`) | `duplicados_ignorados=1`, `EV-BAD` rejeitado, `confirmacao_humana=pendente` | Idempotência na ingestão e rejeição de registros inconsistentes |
| `SIM-09` | Inspeção funcional confirmando perda sem telemetria (`PMV-SIM-01`) | `inspecao_funcional` (`perda_funcao_confirmada=True`), sem telemetria | `qualidade=sem_dados`, `indice=null`, `condicao=critica`, `acao=priorizar_atendimento` | Evidência funcional direta prevalece sobre perda de comunicação |
| `SIM-10` | Corte sem arredondamento na fronteira `80.0` (60/40) | `indisp=16.01 min`, `falhas=1/10` → `indice_exato=79.99` | `condicao=atencao` (não promovido a `normal` por arredondamento) | Aplicação rigorosa do intervalo `[50, 80)` antes de formatar exibição |

### 2.4 Inspeção visual e automatizada do diagrama renderizado (#9)

O conjunto de artefatos renderizados pelo par da frente (`docs/diagramas/arquitetura-cma.drawio`, `arquitetura-cma.svg` e `arquitetura-cma.png`) foi inspecionado tanto pela suíte automatizada (`--repo <worktree_par>`) quanto visualmente:
- **Resultado automatizado sobre o worktree do par:** **17 `PASS` | 2 `WARN` | 0 `FAIL`** (`ARQ-01` e `ARQ-02` aprovados; `arquitetura-cma.svg` com XML válido e `arquitetura-cma.png` em `2002x1990 px`, legível; 22 links relativos verificados com 0 quebrados; restando apenas `RDM-03` e `ARQ-03` pendentes da consolidação do `README.md` em #14).
- **Inspeção visual do PNG (`2002x1990 px`):** tipografia nítida, sem sobreposição ou corte; subtítulo declara explicitamente *"Sprint 1 · Proposta com dados de ativos rodoviários fictícios"*; apresenta `Quarentena` para rejeição na importação, bifurcação explícita após `Qualidade da janela` (`Suficiente` → `Índice e tendência` vs. `Insuficiente` → `Índice indisponível`), ramo dedicado de `Evidência funcional`, convergência em `Diagnóstico da condição`, `Priorização` com versões/janela/eventos, `Painel operacional` e `Decisão humana` preservando a recomendação original.

---

## 3. Verificação do Plano da Sprint 02 e Trade-offs Tecnológicos (#15)

### 3.1 Validação da sequência de implementação

A ordem candidata presente em `docs/plano-sprint-2.md` (`entrada/dados → indicadores → diagnóstico/prioridades → rastreabilidade → painel → validação dos cenários`) é coerente, mas recomenda-se explicitar **dois ajustes estruturais** na versão final de #15:

1. Inserir **Qualidade de Dados & Validação** como etapa explícita entre *Entrada/Dados* e *Indicadores* (pois #5/#7 dependem do gate `valida` vs. `incompleta/desatualizada/sem_dados`).
2. Elevar **Rastreabilidade** de etapa tardia para requisito transversal desde *Indicadores/Diagnóstico* (emitindo `versao_regras`, `janela_referencia` e `evento_ids` na própria saída do motor, antes de construir o painel).

### 3.2 Análise independente de tecnologias candidatas para a Sprint 02

| Camada (Sprint 02) | Opção recomendada (enxuta e proporcional) | Alternativa avaliada | Justificativa técnica e limite |
|---|---|---|---|
| Núcleo de regras, validação e indicadores | **Python 3.11+ (biblioteca padrão + `unittest`/`pytest`)** | Java / Node.js | A equipe já validou proficiência em Python nas Fases 1–3 e na GS; mantém o núcleo determinístico testável offline e sem dependências pesadas |
| Persistência local auditável | **SQLite (`sqlite3` da biblioteca padrão do Python) + importação/exportação CSV/JSON** | Apenas CSV em memória | SQLite oferece restrições de chave primária (`evento_id`), integridade referencial (`ativo_id`), consultas indexadas e trilha *append-only* sem exigir servidor de banco externo (docs.python.org) |
| Camada de apresentação / painel | **Streamlit** (protótipo rápido de painel analítico) ou **FastAPI + HTML/JS leve** | React + microsserviços em nuvem | Streamlit acelera gráficos de tendência, comparação de índices e filtros diretamente sobre o motor Python; FastAPI entra se houver exigência de API REST desacoplada. Infraestrutura de nuvem/mensageria em tempo real fica fora do escopo inicial por inexistência de acesso a sistemas da Motiva |
| Diagramação versionada | **Mermaid (`.mmd`) exportado para `.svg` e `.png`** | Somente ferramenta visual binária | Mantém diff legível em Pull Requests e atende à exigência do enunciado de exibir imagem estática no repositório |

---

## 4. Verificação Independente de Contas, TXT e Pendências de Portal (#15)

### 4.1 Evidências verificadas via GitHub CLI/API e disco (01/12/2026)

| Verificação | Comando / Método | Resultado observado | Situação |
|---|---|---|---|
| Visibilidade e branch padrão do repositório | `gh repo view bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA --json name,visibility,url,defaultBranchRef` | `visibility: PUBLIC`, `defaultBranchRef: main`, URL exata `https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA` | **Confirmado** |
| Aceite dos convites de escrita no GitHub | `gh api repos/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/collaborators` e `.../invitations` | Os 4 colegas (`daviconinck`, `Rocha0306`, `BackesEdu`, `ItsTheContext`) possuem `push: true` (`pull/triage/push`); **0 convites pendentes** | **Confirmado** (atualizar item em `docs/checklist_entrega.md`) |
| Conteúdo byte-a-byte de `repositorio_github.txt` | `python3 -B scripts/verificacao/guilherme/verificar_entregas_guilherme.py` (`TXT-01`) | 61 bytes, UTF-8 sem BOM, 1 linha útil contendo exclusivamente `https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA` | **Confirmado** |

### 4.2 Pendências reais externas ao GitHub (NÃO podem ser marcadas como concluídas)

Conforme consulta ao portal reportada em 01/12/2026 (`msg_1f3e0549f407`), a tentativa automatizada de abrir a atividade `684159` no FIAP ON redirecionou para tela de autenticação. Assim, a leitura de **04/11/2026** permanece como **registro histórico**, e os três itens abaixo continuam **abertos e bloqueantes para o fechamento da issue #15**:

1. **Composição do Grupo 16 no FIAP ON:** aceite de escrita no GitHub **não** inscreve os colegas no grupo acadêmico da FIAP; é necessária conferência autenticada pelo aluno para confirmar os 5 integrantes no Grupo 16.
2. **Submissão real do arquivo `.TXT` no FIAP ON:** prazo histórico registrado em 04/11 é **02/12/2026 às 23h59 (`America/Sao_Paulo`)**; requer reconferência autenticada do formulário, envio do `.TXT` somente após integração final do `README.md` e registro de comprovante real de envio.
3. **Pitch presencial:** o aviso do portal condiciona a nota do Challenge à apresentação de Pitch presencial; trata-se de etapa distinta que não é comprovada pelo envio do `.TXT` nem pela publicação do repositório.

---

## 5. Como Reproduzir a Verificação Automatizada

A partir da raiz do repositório, com Python 3.10+ e sem dependências externas:

```bash
python3 -B scripts/verificacao/guilherme/verificar_entregas_guilherme.py
```

Para saída estruturada em JSON:

```bash
python3 -B scripts/verificacao/guilherme/verificar_entregas_guilherme.py --json
```

### Resultado observado no estado atual da branch (01/12/2026)

- **15 `PASS`**: `TXT-01`, `RDM-01`, `RDM-02`, `PRT-01`, `LNK-01` e todos os 10 cenários de fronteira `SIM-01` a `SIM-10`.
- **4 `WARN` (pendências reais esperadas antes do merge das PRs de produção #9 e #14)**:
  - `RDM-03`: `README.md` ainda contém 7 marcadores de rascunho/seção pendente.
  - `ARQ-01`: nenhuma fonte editável (`.mmd`/`.drawio`) ainda em `docs/diagramas/`.
  - `ARQ-02`: nenhuma imagem exportada (`.svg`/`.png`) ainda em `docs/diagramas/`.
  - `ARQ-03`: `README.md` ainda não incorpora imagem da arquitetura via `![...](...)`.
- **0 `FAIL`**.

Quando as PRs de produção de #1, #9, #14 e #15 forem integradas na `main`, a reexecução do mesmo comando deverá zerar os 4 `WARN` (mantendo `PRT-01` em `PASS` até existir recibo real do portal).

---

## 6. Registro de Coordenação Inter-Frentes (ORCA)

| Message ID | Direção / Destinatário | Assunto / Decisão negociada |
|---|---|---|
| `msg_e9890c05f0b7` | Enviada → Guilherme-Codex (`#1/#9/#15`) | Achados iniciais da API GitHub (público, 4 colaboradores ativos, 0 convites) e pergunta técnica sobre trilha de rastreabilidade e exportação do diagrama |
| `msg_82362643c154` | Enviada → Davi-Codex (`#4/#6/#13`) | Solicitação de campos canônicos, enums, unidades e 3 ativos simulados (+ caso lacunar) para alinhar a arquitetura |
| `msg_3e6bb1b2ed13` | Enviada → Lorenzo-Codex (`#2/#7/#12`) | Solicitação do recorte de equipamentos (Frente 1 A) e regras de fronteira/dados ausentes para diagnóstico |
| `msg_ec70870cb445` | Recebida ← Davi-Codex | Contrato v0.1 confirmado: `CFTV-SIM-01`, `PMV-SIM-01`, `SAT-SIM-01`, referência linear fictícia, identidade de janela `ativo_id + data_hora` (60 min), `evento_id` para deduplicação e caso lacunar do PMV |
| `msg_7f99c506d144` | Recebida ← Lorenzo-Codex | Confirmou Frente 1 A (`CFTV`, `PMV`, `SAT`), cortes não arredondados (`>= 80`, `[50, 80)`, `< 50`), limite de atraso `> 60 min` e prevalência de inspeção funcional confirmada (`critica` com índice nulo) sobre perda isolada de comunicação |
| `msg_2efe380a7061` / `msg_f0273aa073a2` | Recebidas ← Guilherme-Codex | Proposta de camadas de #9, rastreabilidade e caminhos candidatos do diagrama |
| `msg_651f79776595` | Enviada → Guilherme-Codex | Resposta de revisão técnica com 3 ajustes concretos: bifurcação explícita do gate de qualidade, campos de rastreabilidade multi-evento/versionamento e alinhamento de nomes de arquivos (`arquitetura.{mmd,svg,png}` e `.json` vs `.csv`) |
| `msg_1f3e0549f407` | Recebida ← Guilherme-Codex | Confirmação de bloqueio de autenticação na consulta ao portal FIAP ON em 01/12 e dupla conferência da API GitHub |
| `msg_60a7db52f84c` | Enviada → Guilherme-Codex | Pedido de revisão da PR #19 |
| `msg_e87fdc2422a1` | Recebida ← Guilherme-Codex | Revisão da PR #19: confirmou execução de `17 PASS / 2 WARN / 0 FAIL` sobre os arquivos renderizados, adoção de F3-B e alinhamento dos pesos 60/40 (`PMV H=76`) e política `P3 inspecionar` + aviso à central para ausência de dados em criticidade alta (PR #22) |

---

## 7. Limitações desta Verificação

- **Sem dados operacionais reais da Motiva:** todos os testes `SIM-01` a `SIM-10` operam sobre registros sintéticos e pesos didáticos de verificação de fluxo; não representam parâmetros calibrados nem probabilidade real de falha.
- **Sem acesso autenticado ao FIAP ON:** a conferência de Grupo 16, formulário de envio e eventual atualização de prazo/Pitch após 04/11/2026 depende de acesso autenticado do integrante.
- **Sem substituição de revisão humana:** a revisão técnica automatizada e inter-agentes não equivale à revisão pessoal e aprovação acadêmica do aluno.
- **Verificação pré-integração:** os artefatos de produção de #9 (`docs/diagramas/*`) e a consolidação final de #14 (`README.md`) ainda serão verificados novamente após abertura/integração das PRs correspondentes.

---

## 8. Referências Primárias Verificadas

Todas as URLs abaixo foram consultadas e verificadas em **01/12/2026**:

1. **Federal Highway Administration (FHWA / U.S. DOT).** *ARC-IT — Architecture Reference for Cooperative and Intelligent Transportation (Maintenance and Construction Service Packages: MC09 Infrastructure Monitoring, MC10 Asset Tracking).* Disponível em: <https://www.arc-it.net/> e <https://www.arc-it.net/html/servicepackages/servicepackages-areaspsort.html> (HTTP 200 em 01/12/2026). **Relação:** fundamenta a decomposição arquitetural de monitoramento de ativos rodoviários de campo, rastreamento e coordenação de manutenção (#9).
2. **Agência Nacional de Transportes Terrestres (ANTT).** *Portal Institucional — Concessões Rodoviárias (Regulamento das Concessões Rodoviárias / Programa de Exploração da Rodovia — ITS, CFTV, PMV, SAT).* Disponível em: <https://www.gov.br/antt/pt-br> (HTTP 200 em 01/12/2026). **Relação:** contextualiza o papel regulatório e de disponibilidade operacional dos equipamentos rodoviários monitorados no Brasil (#1, #9).
3. **International Organization for Standardization (ISO).** *ISO 55000:2024 — Asset management — Vocabulary, overview and principles* (2ª ed., julho de 2024). Catálogo oficial: <https://www.iso.org/standard/840ac962-b1f6-4fbc-a108-1c8a1bf99a93> (acesso catalográfico via busca oficial em 01/12/2026; endpoint retorna HTTP 403 a requisições automatizadas sem navegador). **Relação:** sustenta os princípios de gestão de ativos orientada a valor, garantia (*assurance*) e rastreabilidade de decisões (#1, #9).
4. **Python Software Foundation.** *`sqlite3` — DB-API 2.0 interface for SQLite databases (Python 3 Standard Library).* Disponível em: <https://docs.python.org/3/library/sqlite3.html> (HTTP 200 em 01/12/2026). **Relação:** embasa a recomendação de persistência local relacional sem servidor externo no plano da Sprint 02 (#15).
5. **Tiangolo / FastAPI.** *FastAPI Official Documentation.* Disponível em: <https://fastapi.tiangolo.com/> (HTTP 200 em 01/12/2026). **Relação:** embasa a análise de alternativa de API REST desacoplada para a Sprint 02 (#15).
6. **Snowflake / Streamlit.** *Streamlit Documentation.* Disponível em: <https://docs.streamlit.io/> (HTTP 200 em 01/12/2026). **Relação:** embasa a análise de alternativa para prototipagem do painel operacional analítico na Sprint 02 (#15).
7. **Mermaid.js.** *Mermaid Documentation — Diagramming and charting tool.* Disponível em: <https://mermaid.js.org/intro/> (HTTP 200 em 01/12/2026). **Relação:** embasa a recomendação de diagramação textual versionável com exportação reproduzível para `.svg`/`.png` (#9).
8. **Equipe CMA (Repositório oficial).** *FIAP-ENTERPRISE-CHALLENGE-MOTIVA.* Disponível em: <https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA> (HTTP 200 em 01/12/2026; visibilidade `PUBLIC` e 4 colaboradores com escrita confirmados via GitHub API). **Relação:** evidência direta de acesso público do avaliador e conferência de `repositorio_github.txt` (#15).
