# Verificação Independente — Frente Lorenzo Mendes Rocha (#2, #7, #12)

> **Escopo e natureza do documento:** Esta é uma entrega complementar de **verificação técnica independente e reproduzível** vinculada às issues [#2](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/2), [#7](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/7) e [#12](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/12) da Sprint 1 (documental) do Enterprise Challenge 2026 — Motiva + FIAP.
> Este documento **não substitui** os arquivos de produção da frente (`docs/pesquisa/equipamentos.md`, `docs/pesquisa/diagnostico.md` e `docs/pesquisa/fontes.md`) e **não equivale à revisão pessoal humana do aluno**.

---

## 1. Objetivo e alinhamento de contrato

A verificação independente testa quatro eixos das issues #2, #7 e #12 contra o contrato compartilhado da equipe (`diagnostico-v1`):

1. **Lastro primário de equipamentos (#2):** conferir se funções, modos de falha, sinais observáveis e impactos de **CFTV**, **PMV fixo** e **SAT** (recorte contratado da Sprint 1) estão amparados em fontes primárias verificáveis, distinguindo falha interna, alimentação, comunicação e evento externo.
2. **Regras de diagnóstico, fórmula de `H`, precedência e fronteiras (#7):** verificar de forma reproduzível a fórmula `H = 100 − (0,6 × (100 × indisponibilidade_min/60) + 0,4 × (100 × verificacoes_falhas/verificacoes_validas))`, cortes **`H >= 80` (normal)**, **`50 <= H < 80` (atenção)** e **`0 <= H < 50` (crítica)**, janela de **60 min** (`0..3600 s` inclusive, 10/10 verificações válidas) e a precedência estrita:
   - **Passo 1:** `FALHA_FUNCIONAL_CONFIRMADA` atual (idade ≤ 60 min, conhecida na avaliação e sem restabelecimento posterior) → **`critica`**, mesmo com `H` nulo (convivendo com o rótulo `dados_insuficientes`, caso `SAT-INSP-1000`) ou com `H >= 50` (caso PMV online com mensagem incorreta).
   - **Passo 2:** sem Passo 1 e sem janela elegível → **`indeterminada`** (`dados_insuficientes`, `H` nulo, caso `PMV-TEL-1100`).
   - **Passos 3–5:** faixas de `H` comparadas antes de arredondar (`< 50`, `[50, 80)`, `[80, 100]`).
3. **Combate a falsos positivos e desacoplamento (#7 ↔ #5/#11):** comprovar que contagem isolada de alarmes não gera risco/criticidade, que contagem `0` em trecho vazio de SAT não constitui prova isolada de defeito físico, que `101` veículos em SAT é uma contagem válida (sem filtro global de sentinelas ambientais) e que `criticidade` não altera `condicao` em #7.
4. **Auditoria de fontes e coerência entre frentes (#12):** conferir diretamente os CSVs de Davi (`dados/ativos_simulados.csv` e `dados/historico_simulado.csv`), os rascunhos de Lorenzo-Codex (`equipamentos.md`, `diagnostico.md`) e as URLs/vínculos da PR #21 de Gabriel-Codex (`manutencao.md`, `painel-ia.md`).

---

## 2. Pesquisa complementar e conferência de fontes primárias (#2 e #12)

Todas as URLs abaixo foram verificadas com resposta **HTTP 200** em **01/12/2026**. Nenhum dado operacional privado da Motiva foi utilizado ou presumido.

### 2.1 Matriz de verificação técnica dos três ativos contratados (CFTV, PMV, SAT)

| Ativo (recorte Sprint 1) | Fonte primária verificada | Falha interna vs. energia/comunicação/externa | Sinais observáveis e confirmação | Limite normativo verificado |
|---|---|---|---|---|
| **CFTV** | **ANTT PER Nova 364**, vol. 1, §3.4.2.4; **NTCIP 1205** (*CCTV Camera Control*); **FHWA** (*Guidelines for TMS Maintenance*, apêndice B) | **Interna:** foco, lente, atuador PTZ, aquecimento/fonte. **Energia/Comm:** queda de alimentação/PoE ou enlace. **Externa:** sujeira, chuva/neblina, cena estática real. | Idade do último quadro útil, nitidez, interrupções, teste visual local vs. CCO e teste PTZ quando aplicável. | **NTCIP 1205** padroniza apenas controle de câmera (pan/tilt/zoom/lente); **não garante** vídeo útil nem entrega universalmente telemetria interna (temperatura/PoE dependem de MIB do fabricante). |
| **PMV fixo** | **ANTT PER Nova 364**, vol. 1, §3.4.2.5; **NTCIP 1203 v03.05**, §3.5.3.1.3.3 (*Pixel Error Status / PixelTest*); **FHWA** (*Guidelines for TMS Maintenance*) | **Interna:** LED/pixel apagado ou travado, erro de controlador/exibição, mensagem divergente da comandada. **Energia/Comm:** queda de alimentação ou enlace remoto. **Externa:** ofuscamento/dano físico. | Legibilidade de caracteres, linhas/colunas e conferência entre mensagem comandada e efetivamente exibida. | Em **NTCIP 1203 v03.05 §3.5.3.1.3.3**, o diagnóstico de pixels depende do recurso `PixelTest` implementado; conexão online/SNMP confirma apenas o enlace, não a correção da mensagem exibida. |
| **SAT** (laço indutivo / radar) | **ANTT PER Nova 364**, vol. 1, §3.4.2.2; **FHWA Traffic Detector Handbook** (3ª ed., Vol. I `FHWA-HRT-06-108` e Vol. II `FHWA-HRT-06-139`, cap. 6) | **Laço:** circuito aberto (fio rompido), curto à terra (umidade/isolamento), deriva de indutância, diafonia. **Radar:** desalinhamento, obstrução no radome, *clutter*. **Comm:** falha de transmissão com coleta local intacta. | Contagem por faixa/intervalo, presença fixa, teste de passagem conhecida observada sem registro no coletor e inspeção técnica (Megger/indutância). | Volume zero em um intervalo pode ser **tráfego realmente vazio** (ex.: madrugada), exigindo passagem de teste ou cruzamento independente para confirmar falha. |

> **Nota complementar sobre Estações Meteorológicas (SCA/RWIS — fora do recorte mínimo da Sprint 1):** A norma **NTCIP 1204 v04.26** define valores sentinela por objeto e unidade específicos (ex.: `1001` em temperatura e `101` em umidade, §§5.11.3.9 e 5.8.1). Esse tratamento **não deve ser aplicado como filtro global** na regra principal do CMA: no recorte CFTV/PMV/SAT, um valor `101` em contagem veicular de SAT é perfeitamente válido.

### 2.2 Registro de fontes primárias verificadas

| # | Título | Instituição / Autor | URL | Consulta e status | Afirmação sustentada |
|---|---|---|---|---|---|
| 1 | *Programa de Exploração da Rodovia (PER) — Nova 364, vol. 1, §§3.4.2.2, 3.4.2.4 e 3.4.2.5* | ANTT (Gov.br) | https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/@@download/file | 01/12/2026 (HTTP 200) | Exemplo contratual público brasileiro das funções de SAT (§3.4.2.2), CFTV (§3.4.2.4) e PMV (§3.4.2.5). |
| 2 | *Dynamic Message Signs (NTCIP 1203 v03.05, §3.5.3.1.3.3)* | NTCIP Joint Committee (AASHTO/ITE/NEMA) | https://www.ntcip.org/dynamic-message-signs/ | 01/12/2026 (HTTP 200) | Escopo de monitoramento de PMV/DMS e dependência do recurso `PixelTest` para detecção de falhas de pixel. |
| 3 | *Closed Circuit Television (NTCIP 1205)* | NTCIP Joint Committee (AASHTO/ITE/NEMA) | https://www.ntcip.org/closed-circuit-television/ | 01/12/2026 (HTTP 200) | Escopo restrito a controle PTZ/lente de CFTV, sem garantia de vídeo útil ou telemetria interna universal. |
| 4 | *Environmental Sensor Station (NTCIP 1204 v04.26)* | NTCIP Joint Committee (AASHTO/ITE/NEMA) | https://www.ntcip.org/environmental-sensor-station/ | 01/12/2026 (HTTP 200) | Referência complementar para ESS/SCA (sentinelas `1001`/`101` por objeto/unidade, não aplicáveis globalmente a SAT/PMV/CFTV). |
| 5 | *Traffic Detector Handbook: Third Edition — Volume I (FHWA-HRT-06-108)* | FHWA (Klein, Mills, Gibson, 2006) | https://www.fhwa.dot.gov/publications/research/operations/its/06108/ | 01/12/2026 (HTTP 200) | Tecnologias de detecção de tráfego (laços indutivos e radares) e fatores operacionais. |
| 6 | *Traffic Detector Handbook: Third Edition — Volume II (FHWA-HRT-06-139)* | FHWA (Klein, Mills, Gibson, 2006) | https://www.fhwa.dot.gov/publications/research/operations/its/06139/ | 01/12/2026 (HTTP 200) | Modos de falha, testes de isolamento/indutância e manutenção de detectores de tráfego. |
| 7 | *Guidelines for Transportation Management Systems Maintenance Concept and Plans (FHWA-OP-04-011)* | FHWA (Vick & Sumner, 2002) | https://tmcpfs.ops.fhwa.dot.gov/cfprojects/uploaded_files/Guidelines%20for%20TMS%20Maintenance.pdf | 01/12/2026 (HTTP 200) | Relação entre manutenção e funções do CCO, com exemplos de inspeção de CFTV e PMV (apêndice B). |
| 8 | *Operations & Maintenance Best Practices (Release 3.0, §§5.2–5.4)* | DOE / FEMP (2010) | https://www.energy.gov/sites/default/files/2020/04/f74/omguide_complete_w-eo-disclaimer.pdf | 01/12/2026 (HTTP 200) | Verificada na auditoria da PR #21 (`manutencao.md`): comparação entre corretiva, preventiva e preditiva. |
| 9 | *e-Handbook of Statistical Methods (§4.1.4.1)* | NIST / SEMATECH | https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm | 01/12/2026 (HTTP 200) | Verificada na auditoria da PR #21: ajuste linear simples e limites frente a extrapolação/outliers. |
| 10 | *Understanding Success Criterion 1.4.1: Use of Color (WCAG 2.2)* | W3C | https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html | 01/12/2026 (HTTP 200) | Verificada na auditoria da PR #21 (`painel-ia.md`): rótulos e símbolos além da cor. |
| 11 | *Artificial Intelligence Risk Management Framework (AI RMF 1.0)* | NIST (2023) | https://doi.org/10.6028/NIST.AI.100-1 | 01/12/2026 (HTTP 200) | Verificada na auditoria da PR #21 (`painel-ia.md`): transparência, supervisão humana e limites de IA. |

---

## 3. Verificação reproduzível de `diagnostico-v1` e dos CSVs de Davi (#7 e #6)

O verificador determinístico [`scripts/verificacao/lorenzo/verificar_diagnostico.py`](../../scripts/verificacao/lorenzo/verificar_diagnostico.py) reproduz de forma independente a fórmula de `H`, a validação de janela (60 min, 10/10 verificações), a precedência estrita do Passo 1 ao Passo 5 e os casos exatos dos CSVs de Davi (`dados/ativos_simulados.csv` e `dados/historico_simulado.csv`).

### 3.1 Como reproduzir

```sh
python3 scripts/verificacao/lorenzo/verificar_diagnostico.py
python3 scripts/verificacao/lorenzo/verificar_diagnostico.py --json
```

### 3.2 Resultados verificados (17 casos + 1 invariante)

Todos os dados são **sintéticos e fictícios** (`SIM-01`, trechos `Alfa`, `Beta` e `Gama`, sem GPS real nem dados da Motiva).

| Caso | Ativo / Evento | Entradas principais | `H` esperado | Condição | Qualidade | Conf. humana | Resultado |
|---|---|---|---|---|---|---|---|
| `C01_csv_cftv_sim_01_10h05` | `CFTV-SIM-01` · `CFTV-TEL-1000` | `indisp=0`, `falhas=0/10`, `idade=300s`, `crit=media` | `100.0` | `normal` | `valida` | Não | **PASS** |
| `C02_csv_pmv_sim_01_10h05` | `PMV-SIM-01` · `PMV-TEL-1000` | `indisp=12`, `falhas=3/10`, `idade=300s`, `crit=alta` | `76.0` | `atencao` | `valida` | Não | **PASS** |
| `C03_csv_sat_sim_01_10h05_um_alarme` | `SAT-SIM-01` · `SAT-TEL-1000` + `SAT-INSP-1000` | `indisp=54`, `falhas=9/10`, `FALHA_FUNCIONAL_CONFIRMADA`, `1 alarme`, `crit=alta` | `10.0` | `critica` | `valida` | Sim | **PASS** |
| `C04_csv_sat_insp_1000_isolada_h_nulo` | `SAT-SIM-01` · `SAT-INSP-1000` | Sem janela elegível + `FALHA_FUNCIONAL_CONFIRMADA` (`300s`) | `None` | `critica` | `dados_insuficientes` | Sim | **PASS** |
| `C05_csv_pmv_tel_1100_sem_resposta` | `PMV-SIM-01` · `PMV-TEL-1100` | `validas=0/10`, `indisp=None`, `falhas=None`, `CANAL_SEM_RESPOSTA` | `None` | `indeterminada` | `dados_insuficientes` | Sim | **PASS** |
| `C06_csv_pmv_serie_08h00_e_09h00` | `PMV-SIM-01` · `PMV-TEL-0800` | `indisp=6`, `falhas=0/10` | `94.0` | `normal` | `valida` | Não | **PASS** |
| `C07_csv_pmv_tel_0900` | `PMV-SIM-01` · `PMV-TEL-0900` | `indisp=6`, `falhas=2/10` | `86.0` | `normal` | `valida` | Não | **PASS** |
| `C08_fronteira_h_80_inclusivo_idade_3600s` | `PMV-FRT-01` · `FRT-80` | `indisp=20`, `falhas=0/10`, `idade=3600s` (=60 min) | `80.0` | `normal` | `valida` | Não | **PASS** |
| `C09_fronteira_h_79_atencao` | `PMV-FRT-02` · `FRT-79` | `indisp=21`, `falhas=0/10` | `79.0` | `atencao` | `valida` | Não | **PASS** |
| `C10_fronteira_h_50_inclusivo_atencao` | `SAT-FRT-01` · `FRT-50` | `indisp=30`, `falhas=5/10` | `50.0` | `atencao` | `valida` | Não | **PASS** |
| `C11_fronteira_h_49_critica` | `SAT-FRT-02` · `FRT-49` | `indisp=31`, `falhas=5/10` | `49.0` | `critica` | `valida` | Sim | **PASS** |
| `C12_fronteira_idade_3601s_desatualizada` | `CFTV-FRT-TTL` · `FRT-TTL-3601` | `idade=3601s` (60 min + 1 s), `indisp=0`, `falhas=0/10` | `None` | `indeterminada` | `dados_insuficientes` | Sim | **PASS** |
| `C13_janela_incompleta_9_de_10_validas` | `CFTV-FRT-9` · `FRT-COBERTURA-9` | `validas=9/10`, `indisp=0`, `falhas=0` | `None` | `indeterminada` | `dados_insuficientes` | Sim | **PASS** |
| `C14_inconsistencia_falhas_maior_que_validas` | `SAT-INV-01` · `FRT-INCONS` | `falhas=11 > validas=10` | `None` | `indeterminada` | `dados_insuficientes` | Sim | **PASS** |
| `C15_pmv_online_mensagem_incorreta_prevalece` | `PMV-ADV-MSG` · `PMV-INSP-MSG` | Online (`H=100.0`) + `FALHA_FUNCIONAL_CONFIRMADA` (mensagem incompatível com interdição) | `100.0` | `critica` | `valida` | Sim | **PASS** |
| `C16_sat_volume_zero_trecho_vazio_e_contagem_101` | `SAT-ADV-ZERO` · `SAT-TEL-ZERO` | Volume zero em trecho vazio sem falha confirmada; contagem `101` aceita como válida | `100.0` | `normal` | `valida` | Não | **PASS** |
| `C17_adversarial_muitos_alarmes_nao_criticos` | `PMV-ADV-ALR` · `PMV-TEL-ALR` | `28` alarmes não críticos com `H=100.0` | `100.0` | `normal` | `valida` | Não | **PASS** |
| `INV01_desacoplamento_criticidade` | `PMV-DESAC-01/02` | Mesmo `H=76.0` com `criticidade=baixa` vs. `alta` | `76.0` | `atencao` (igual) | `valida` | Não | **PASS** |

Saída real observada em 01/12/2026:
```text
Resumo: 17/17 casos + 1 invariante aprovados (falhas=0).
```

---

## 4. Achados de auditoria entre frentes (#12) e comunicação ORCA

### 4.1 Achados concretos encaminhados aos responsáveis

| Artefato auditado | Achado verificado | Ação / Destinatário |
|---|---|---|
| **Davi-Codex** (`dados/ativos_simulados.csv`, `dados/historico_simulado.csv`) | Todos os 3 ativos (`CFTV-SIM-01` Alfa média, `PMV-SIM-01` Beta alta, `SAT-SIM-01` Gama alta) e os eventos `CFTV-TEL-1000` (`H=100`), `PMV-TEL-0800/0900/1000` (`H=94/86/76`), `SAT-TEL-1000` (`H=10`), `SAT-INSP-1000` (`FALHA_FUNCIONAL_CONFIRMADA`) e `PMV-TEL-1100` (`CANAL_SEM_RESPOSTA`) fecham exatamente com `diagnostico-v1`. | Conferido e validado (`C01`–`C07`). |
| **Lorenzo-Codex** (`docs/pesquisa/equipamentos.md`, `docs/pesquisa/diagnostico.md`) | Ordem das 5 regras, cortes `50/80`, janela `60 min`, precedência de `FALHA_FUNCIONAL_CONFIRMADA`, caso `PMV-TEL-1100` e bordas `80/79/50/49/3601s` estão 100% coerentes com Davi. Nota menor: a issue #12 nomeia `docs/revisao-fontes.md`, enquanto os links internos em `equipamentos.md` apontam para `docs/pesquisa/fontes.md` — manter caminho consistente no README final. | Reportado via ORCA a Lorenzo-Codex. |
| **Gabriel-Codex** (PR #21: `docs/pesquisa/manutencao.md`, `docs/pesquisa/painel-ia.md`) | **6 de 6 URLs externas retornaram HTTP 200** em 01/12/2026 (FHWA, DOE/FEMP, ANTT PER Nova 364, NIST/SEMATECH, W3C WCAG 2.2, NIST AI RMF 1.0). **Divergência factual encontrada em `painel-ia.md` (linha 24):** o texto afirma que "`SAT-ALR-1000` registra a falha funcional atual confirmada", mas no CSV de Davi `SAT-ALR-1000` é o alarme contextual (`SAT_SEM_LEITURA`) e **`SAT-INSP-1000`** é a inspeção com `FALHA_FUNCIONAL_CONFIRMADA`. | Reportado via ORCA em resposta à `msg_787d863fcbf4` para correção na PR #21. |

### 4.2 Registro de mensagens ORCA (01/12/2026)

- **Lorenzo-Codex (#2, #7, #12):** `msg_d156ce523a90` (alinhamento inicial), `msg_0ae0932bd0b8` (revisão PR #16), `msg_1170d8a2ccbe` / `msg_ca9f73e45904` (ativos e casos PMV/SAT), `msg_1f19fe0d31de` e `msg_9d839f875b18` (revisão do par recebida e aplicada nesta atualização).
- **Davi-Codex (#4, #6, #13):** `msg_0625cc38718f` (interface de campos/CSVs).
- **Eduardo-Codex (#5, #8, #11):** `msg_ba32e32579c2` (interface índice/priorização).
- **Guilherme-Codex (#1, #9, #15):** `msg_1905a96cce7e` / `msg_b1ad7d87f858` (confirmação do fluxo na arquitetura: validação de qualidade antes do índice, evidência funcional independente levando a crítica sem índice, recorte CFTV/PMV/SAT de 60 min).
- **Gabriel-Codex (#3, #10, #14):** `msg_11d3694930fa` / `msg_787d863fcbf4` (auditoria de fontes e achado `SAT-INSP-1000` na PR #21).

---

## 5. Limitações e pendências reais

1. **Hipóteses didáticas da Sprint 1:** os pesos `0,6 / 0,4`, os cortes `80 / 50` e a janela de `60 min` (10/10 verificações) são hipóteses propostas pela equipe e não parâmetros oficiais da Motiva.
2. **Dados sintéticos:** todos os 17 casos verificados utilizam registros simulados e localização fictícia (`SIM-01`, Alfa/Beta/Gama), sem dados operacionais reais da Motiva.
3. **Revisão das demais PRs em andamento:** a auditoria da PR #21 foi concluída; a conferência final do `README.md` consolidado depende da integração das demais frentes.
4. **Revisão humana:** esta verificação técnica não substitui a revisão nem a aprovação pessoal dos alunos integrantes do grupo.
