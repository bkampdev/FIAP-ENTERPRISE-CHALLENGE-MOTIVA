# Verificação independente — Frente de Eduardo Backes Klauck (Issues #5, #8 e #11)

## 1. Escopo, natureza e premissas

Este documento registra a **verificação técnica independente** dos modelos, fórmulas, fronteiras, tendências e regras de priorização da frente de **Eduardo Backes Klauck (@BackesEdu)**, cobrindo as issues **#5** (índice de saúde 0–100), **#8** (análise de tendências e limites da previsão de degradação) e **#11** (priorização por condição, risco qualitativo e criticidade).

Premissas metodológicas explícitas:
- **Hipóteses didáticas, não parâmetros oficiais:** os pesos ($0{,}6$ e $0{,}4$), a janela de $60\text{ min}$ com $10$ verificações previstas, os limiares ($80$ e $50$) e a matriz de ações são hipóteses da equipe para a Sprint 1, **não** padrões oficiais da Motiva.
- **Dados exclusivamente sintéticos:** todos os registros (`CFTV-SIM-01`, `PMV-SIM-01`, `SAT-SIM-01`, `PMV-TEL-1100` e cenários de estresse) são simulados para teste de aderência e rastreabilidade; nenhum dado operacional real da Motiva foi utilizado.
- **Separação conceitual rigorosa:** índice de saúde ($H$), qualidade do dado, condição atual (#7), risco qualitativo de progressão (#8), criticidade operacional (#2/#4) e prioridade de atendimento (#11) são dimensões separadas. $H$ **não** é probabilidade calibrada de falha, e a Sprint 1 **não** reivindica ganho real de manutenção ou redução medida de falhas.
- **Natureza da revisão:** esta é uma verificação técnica automatizada/reproduzível de contratos e cálculos; **não** constitui aprovação pessoal do aluno.

---

## 2. Verificação do Índice de Saúde 0–100 (Issue #5)

### 2.1 Variáveis, unidades, normalização e fórmula

Contrato alinhado com `#4`/`#6` (Davi), `#2`/`#7` (Lorenzo) e a entrega principal de `#5` (Eduardo):

| Variável | Campo no contrato | Unidade | Domínio válido | Direção de piora | Peso |
|---|---|---|---|---|---|
| Indisponibilidade na janela | `indisponibilidade_min` | minutos inteiros (`min`) | $[0, 60]$ | Maior = pior | $w_1 = 0{,}6$ |
| Verificações com falha | `verificacoes_falhas` | contagem inteira | $0 \le f \le v$ | Maior = pior | $w_2 = 0{,}4$ |
| Verificações válidas | `verificacoes_validas` | contagem inteira | $0 \le v \le 10$ | Menor = menor cobertura | Pré-requisito ($v = 10$) |
| Verificações previstas | `verificacoes_previstas` | contagem inteira | $10$ (fixo na janela de $60\text{ min}$) | — | Referência |
| Idade do fim da janela | `idade_janela_min` | minutos (`min`) | $\ge 0$ | Maior = mais defasado | Pré-requisito ($\le 60\text{ min}$) |

**Pré-condições de validade para calcular $H$:**
1. `verificacoes_validas == verificacoes_previstas == 10` (cobertura 10/10);
2. `indisponibilidade_min` e `verificacoes_falhas` presentes e dentro do domínio;
3. `idade_janela_min <= 60` min.

Se qualquer pré-condição falhar, **$H$ é nulo (`null`)**, `qualidade_dado` é marcada como `insuficiente` ou `desatualizada`, e a condição resultante é `indeterminada` (salvo sobreposição por falha funcional severa confirmada).

**Fórmula (calculada sem arredondamento para uso nas regras):**

$$I = 100 \cdot \frac{\text{indisponibilidade\_min}}{60}, \qquad F = 100 \cdot \frac{\text{verificacoes\_falhas}}{\text{verificacoes\_validas}}$$

$$H = 100 - 0{,}6 \cdot I - 0{,}4 \cdot F$$

Simplificação algébrica equivalente sob `verificacoes_validas = 10` e janela de `60 min`:

$$H = 100 - \text{indisponibilidade\_min} - 4 \cdot \text{verificacoes\_falhas}$$

Cada minuto de indisponibilidade reduz $H$ em exatamente $1{,}0$ ponto, e cada verificação com falha (em 10 válidas) reduz $H$ em $4{,}0$ pontos. Nos extremos do domínio: $(0, 0) \mapsto H = 100{,}0$ e $(60, 10) \mapsto H = 0{,}0$.

### 2.2 Conferência manual dos três ativos base + caso de dado ausente

| Ativo (sintético) | Tipo | `u` (min) | `f / v` | $I$ | $F$ | Cálculo $100 - 0{,}6I - 0{,}4F$ | $H$ esperado | Qualidade | Condição (#7) |
|---|---|---:|---:|---:|---:|---|---:|---|---|
| `CFTV-SIM-01` | CFTV | 0 | 0 / 10 | 0,0 | 0,0 | $100 - 0 - 0$ | **100,00** | `valida` | `normal` |
| `PMV-SIM-01` | PMV | 12 | 3 / 10 | 20,0 | 30,0 | $100 - 12 - 12$ | **76,00** | `valida` | `atencao` |
| `SAT-SIM-01` | SAT | 54 | 9 / 10 | 90,0 | 90,0 | $100 - 54 - 36$ | **10,00** | `valida` | `critica` |
| `PMV-TEL-1100` | PMV | vazio | vazio / 0 | — | — | Bloqueado ($v = 0 < 10$) | **nulo** | `insuficiente` | `indeterminada` |

### 2.3 Fixtures de borda e estresse (explicitamente separadas dos CSVs de Davi)

> **Separação de origem:** os casos abaixo (`FIX-*`) são **fixtures sintéticas de borda** criadas especificamente para teste de estresse do modelo; **não** fazem parte dos arquivos `dados/ativos_simulados.csv` e `dados/historico_simulado.csv` mantidos pela frente de Davi (#4/#6).

| Caso de teste (fixture de borda) | Entradas (`u`, `f/v`, idade, falha severa) | $H$ obtido | Condição obtida | Prioridade | Risco prevenido |
|---|---|---|---|---|---|
| Fronteira superior `Normal` | $H = 80{,}00$ | 80,00 | `normal` | P4 | Limite inclusivo ($H \ge 80$) |
| Fronteira logo abaixo de `Normal` | $H = 79{,}99$ | 79,99 | `atencao` | P2/P3 | Proibição de arredondar para cima |
| Fronteira inferior `Atenção` | $H = 50{,}00$ | 50,00 | `atencao` | P2/P3 | Limite inclusivo ($50 \le H < 80$) |
| Fronteira logo abaixo de `Atenção` | $H = 49{,}99$ | 49,99 | `critica` | P1 | Limite exclusivo ($H < 50$) |
| Extremo inferior | $u=60$, $f=10/10$ | 0,00 | `critica` | P1 | Fechamento da escala em $0$ |
| Condição crítica com criticidade baixa | `critica`, `baixa`, risco `indeterminado` | — | `critica` | **P1** | Política principal atribui P1 a toda condição crítica |
| Baixa cobertura sem falha (`FIX-CFTV-INC`) | $u=0$, $f=0$, $v=2/10$, idade $5\text{ min}$ | `nulo` | `indeterminada` | **P3** | Evita $H=100$ com $80\%$ de perda de telemetria |
| Janela desatualizada (`FIX-CFTV-OLD`) | $u=0$, $f=0$, $v=10/10$, idade $61\text{ min}$ | `nulo` | `indeterminada` | **P3** | Evita usar leitura obsoleta como estado atual |
| Mascaramento de falha severa (`FIX-PMV-MASK`) | $u=6$, $f=10/10$, idade $5\text{ min}$, falha confirmada = `True` | 54,00 | `critica` (override) | **P1** | Sem override, $H=54$ cairia em `atencao` apesar de $100\%$ de falha |
| Entradas fora de domínio (`FIX-ERR-*`) | $u=65$; $f=9 > v=8$; $u=-1$ | Erro (`ValueError`) | Rejeitado | — | Garante invariante $H \in [0, 100]$ |

**Limitação estrutural declarada (colinearidade):** em quedas contínuas de comunicação ou energia (como `SAT-SIM-01`, $u=54\text{ min}$ e $f=9/10$), indisponibilidade e falhas de verificação refletem parcialmente o mesmo evento físico. A ponderação $0{,}6 / 0{,}4$ é mantida como hipótese didática transparente na Sprint 1 e deve ser recalibrada ou ortogonalizada com dados históricos reais na Sprint 2.

---

## 3. Verificação da Análise de Tendências e Regressão Linear Simples (Issue #8)

### 3.1 Conferência manual da série sintética do PMV

Série de 3 janelas consecutivas de $1\text{ h}$ para `PMV-SIM-01` (todas com $v = 10/10$):

| Janela ($t$, referencial `0, 1, 2`) | Janela ($t'$, referencial `1, 2, 3`) | `u` (min) | `f / v` | $H(t)$ | Variação adjacente $\Delta H$ |
|---:|---:|---:|---:|---:|---:|
| $t = 0$ | $t' = 1$ | 6 | 0 / 10 | **94,00** | — |
| $t = 1$ | $t' = 2$ | 6 | 2 / 10 | **86,00** | $-8{,}00$ pontos |
| $t = 2$ | $t' = 3$ | 12 | 3 / 10 | **76,00** | $-10{,}00$ pontos |

Cálculo por mínimos quadrados ordinários (OLS) no referencial adotado $t = [0, 1, 2]$:
- Médias: $\bar{t} = \frac{0+1+2}{3} = 1{,}0$, $\bar{H} = \frac{94+86+76}{3} = \frac{256}{3} \approx 85{,}3333$.
- Desvios de $t$: $[-1, 0, +1] \implies S_{tt} = (-1)^2 + 0^2 + 1^2 = 2$.
- Soma dos produtos cruzados: $S_{tH} = (-1)(94 - \bar{H}) + 0 \cdot (86 - \bar{H}) + (1)(76 - \bar{H}) = 76 - 94 = -18$.
- **Inclinação:** $\hat{\beta}_1 = \frac{S_{tH}}{S_{tt}} = \frac{-18}{2} = \mathbf{-9{,}00\text{ pontos/h}}$.
- **Intercepto ($t = 0, 1, 2$):** $\hat{\beta}_0 = \bar{H} - \hat{\beta}_1 \bar{t} = \frac{256}{3} - (-9)(1) = \frac{283}{3} \approx \mathbf{94{,}33}$.
- **Resíduos:** $e_0 = -0{,}33$, $e_1 = +0{,}67$, $e_2 = -0{,}33 \implies \text{SSE} = \frac{2}{3} \approx 0{,}6667$, $\text{SST} = \frac{488}{3} \approx 162{,}6667$, **$R^2 \approx 0{,}9959$**.
- **Projeção ilustrativa $+1\text{ h}$ ($t = 3$):** $\hat{H}(3) = \frac{283}{3} - 9(3) = \frac{202}{3} \approx \mathbf{67{,}33}$ pontos.

### 3.2 Limites matemáticos e operacionais comprovados

1. **Insensibilidade ao ponto central com $n = 3$ igualmente espaçados:** como $t_2 - \bar{t} = 0$, o termo $(t_2 - \bar{t})(H_2 - \bar{H})$ se anula identicamente, reduzindo a inclinação a $\hat{\beta}_1 = \frac{H_3 - H_1}{2}$. Testando $H_2 \in \{94, 86, 76\}$, o script confirma que $\hat{\beta}_1$ permanece exatamente **$-9{,}00$ pontos/h** nos três casos. Por isso, a análise do par combina a inclinação com a conferência das duas quedas adjacentes ($\Delta_1 = -8$, $\Delta_2 = -10$) e reserva a definição do número mínimo operacional de janelas para validação na Sprint 2.
2. **Aceleração não linear não capturada pela reta:** a queda acelerou de $-8$ para $-10$ pontos/h (concavidade negativa); conforme o princípio de linearização local (Taylor de 1ª ordem), uma reta só aproxima localmente o comportamento em torno dos dados observados.
3. **Efeito ampulheta e saída de domínio na extrapolação:** segundo o *NIST/SEMATECH e-Handbook of Statistical Methods* (seção 4.1.4.1), modelos lineares têm propriedades pobres de extrapolação e a variância de predição cresce com $(t_h - \bar{t})^2$. Com $n = 3$ há apenas $n - 2 = 1$ grau de liberdade. Além disso:
   - Extrapolando para $t = 11$ no referencial `0, 1, 2`, obtém-se $\hat{H}(11) = -4{,}67 < 0$ (fora do domínio $[0, 100]$).
   - No referencial alternativo `1, 2, 3` ($\hat{\beta}_0 = 103{,}33$), retroprojetar para $t' = 0$ gera $\hat{H}(0) = 103{,}33 > 100$ (também fora do domínio).
4. **Regressão não é causa nem dispara ordem de serviço automática:** a reta é exibida no painel (#10) como sinal auxiliar com aviso de janela curta e exige revisão humana; **não** prevê data exata de quebra e **não** abre ordem de serviço automaticamente.

---

## 4. Verificação da Priorização por Condição, Risco e Criticidade (Issue #11)

### 4.1 Prevenção de contagem dupla e política principal (P1–P4)

Para evitar duplicar evidência (usar $H$ ou a falha atual para definir a condição e novamente para inflar o risco ou o desempate), a política principal verificada mantém três eixos estritamente separados:
- **Condição (de #7):** foto atual via $H$ sem arredondar, qualidade do dado e sobreposição de falha funcional severa confirmada (`critica`, `indeterminada`, `atencao`, `normal`).
- **Risco qualitativo de progressão (de #8):** classificado como **`elevado`** somente quando há **3 janelas comparáveis**, **duas quedas adjacentes** ($\Delta_1 < 0$ e $\Delta_2 < 0$) **e** $\hat{\beta}_1 \le -5{,}0$ pontos/h. Na ausência de série de 3 janelas comparáveis (como `CFTV-SIM-01` e `SAT-SIM-01` no cenário base), o risco é **`indeterminado`** — **sem converter a falha atual em risco**.
- **Criticidade operacional (de #2/#4):** impacto viário e existência de alternativa (`alta`, `media`, `baixa`); no cenário base: `CFTV-SIM-01 = media`, `PMV-SIM-01 = alta`, `SAT-SIM-01 = alta`.

| Prioridade | Ação recomendada | Regra da política principal (#11) | Confirmação humana |
|---|---|---|---|
| **P1** | **Priorizar atendimento** | **Toda** condição `critica` (inclusive criticidade `baixa` e casos de sobreposição de falha severa confirmada) | Sim |
| **P2** | **Programar manutenção** | Condição `atencao` com (`criticidade == alta` **OU** `risco == elevado`) | Sim |
| **P3** | **Inspecionar** | Condição `indeterminada`; **OU** demais `atencao` (`media`/`baixa` sem risco elevado); **OU** `normal` com `risco == elevado` | Sim |
| **P4** | **Monitorar** | Demais condições `normal` (`risco != elevado`) | Não |

**Critério de desempate determinístico (sem reusar $H$ nem tendência):**
1. Prioridade (`P1` → `P4`);
2. Criticidade decrescente (`alta` → `media` → `baixa`);
3. Abertura mais antiga (carimbo temporal crescente);
4. `ativo_id` em ordem lexicográfica crescente.

### 4.2 Filas separadas por instante (10:05 vs 11:05) e comparação controlada

Um mesmo ativo não pode aparecer em duas prioridades na fila do mesmo instante; por isso, o fechamento completo das 10:00 (avaliado às **10:05**, idade `5 min`) e o evento incompleto das 11:00 (`PMV-TEL-1100`, avaliado às **11:05**, idade `5 min`) são verificados em instantes separados:

**Fila das 10:05 (fechamento das 10:00, idade `5 min`):**
1. **`[P1]` `SAT-SIM-01`** ($H = 10{,}00$, `critica`, `alta`, risco `indeterminado`) → **Priorizar atendimento**
2. **`[P2]` `PMV-SIM-01`** ($H = 76{,}00$, `atencao`, `alta`, risco `elevado` por 3 janelas com $\Delta = [-8, -10]$ e $\beta_1 = -9{,}00$ pts/h) → **Programar manutenção**
3. **`[P4]` `CFTV-SIM-01`** ($H = 100{,}00$, `normal`, `media`, risco `indeterminado`) → **Monitorar**

**Instante separado das 11:05 (fechamento incompleto das 11:00, idade `5 min`):**
- **`[P3]` `PMV-TEL-1100`** ($H =$ nulo, `indeterminada`, `alta`, risco `indeterminado`) → **Inspecionar** (ausência de telemetria nunca vira `Monitorar`, e o fechamento das 10:00 permanece datado sem preencher a lacuna).

**Comparação controlada de mesma condição ($H = 76{,}0$, atraso `5 min`, risco `indeterminado`):**
- **`[P2]` `PMV-CONT-H76`** (`atencao`, `criticidade = alta`, `risco = indeterminado`) → **Programar manutenção**
- **`[P3]` `CFTV-HIST-H76`** (`atencao`, `criticidade = media`, `risco = indeterminado`) → **Inspecionar**

Isso comprova que, mantendo condição, atraso e risco controlados, a criticidade operacional altera a prioridade (`P2` vs `P3`), demonstrando que a ordenação não depende apenas de contagem de alarmes ou de $H$ isolado.

---

## 5. Reprodução automatizada (script e saída observada)

Script independente (somente biblioteca padrão Python): [`scripts/verificacao/eduardo/verificar_modelo.py`](../../scripts/verificacao/eduardo/verificar_modelo.py). Quando `dados/ativos_simulados.csv` e `dados/historico_simulado.csv` (frente de Davi) forem integrados à `main`, o script detecta e verifica automaticamente sua leitura; até lá, reproduz integralmente os registros acordados no contrato ORCA e mantém as fixtures de borda (`FIX-*`) explicitamente separadas.

Comando executado:

```bash
python3 scripts/verificacao/eduardo/verificar_modelo.py
```

Saída observada:

```text
=== 1A. FILA DAS 10:05 (FECHAMENTO 10:00, IDADE 5 MIN — CONTRATO #4/#6) ===
  #1 [P1] SAT-SIM-01 | H=10.00 (valida) | cond=critica | crit=alta | risco=indeterminado -> Priorizar atendimento
  #2 [P2] PMV-SIM-01 | H=76.00 (valida) | cond=atencao | crit=alta | risco=elevado -> Programar manutenção
  #3 [P4] CFTV-SIM-01 | H=100.00 (valida) | cond=normal | crit=media | risco=indeterminado -> Monitorar

=== 1B. INSTANTE SEPARADO DAS 11:05 (PMV-TEL-1100 INCOMPLETO ÀS 11:00 — CONTRATO #6) ===
  [P3] PMV-TEL-1100 | H=nulo (insuficiente) | cond=indeterminada | crit=alta | risco=indeterminado -> Inspecionar

=== 2. FIXTURES DE BORDA E ESTRESSE (SEPARADAS DOS CSVs DE DAVI) ===
  Fronteiras exatas sem arredondamento (80.0, 79.99, 50.0, 49.99, 0.0): OK
  Condição crítica com criticidade baixa -> P1 (Priorizar atendimento): OK
  Fixture cobertura incompleta (2/10, u=0, f=0): H=nulo, indeterminada -> P3 (OK)
  Fixture janela desatualizada (idade=61 min): H=nulo, indeterminada -> P3 (OK)
  Fixture mascaramento (u=6, f=10/10): H=54.0 -> override=critica -> P1 (OK)
  Fixture validação de domínio (u>60, f>v, u<0): rejeitadas com ValueError (OK)

=== 3. CONFERÊNCIA DE TENDÊNCIA E REGRESSÃO LINEAR SIMPLES (#8) ===
  PMV H=[94, 86, 76] em t=[0,1,2]: beta1=-9.00 pts/h, beta0=94.33, R2=0.9959, quedas=[-8.0, -10.0], risco=elevado
  Projeções ilustrativas (t=[0,1,2]): H(3)=67.33 (+1h), H(11)=-4.67 (fora <0); sensibilidade t=[1,2,3]: H(0)=103.33 (fora >100)
  Fragilidade n=3: H2 em {94, 86, 76} mantém beta1=-9.00 pts/h (peso zero no ponto central)

=== 4. MESMA CONDIÇÃO (H=76, ATRASO 5 MIN, RISCO INDETERMINADO CONTROLADO) (#11) ===
  [P2] PMV-CONT-H76 (H=76.0, cond=atencao, crit=alta, risco=indeterminado, atraso=5 min) -> Programar manutenção
  [P3] CFTV-HIST-H76 (H=76.0, cond=atencao, crit=media, risco=indeterminado, atraso=5 min) -> Inspecionar

=== 5. CSVs DE DAVI NO WORKTREE ===
  dados/ativos_simulados.csv e dados/historico_simulado.csv ainda não foram integrados à main; verificação executada sobre os registros acordados no contrato ORCA.

TODOS OS TESTES DE VERIFICAÇÃO PASSARAM COM SUCESSO.
```

---

## 6. Negociação de contratos e rastreabilidade via ORCA

| Mensagem (ID) | Interlocutor | Assunto / Decisão negociada |
|---|---|---|
| `msg_13b14c65799a` → `msg_7e5566e639e6` → `msg_28ca6485a798` | Eduardo Codex (par, #5/#8/#11) | Conferência aritmética de $H$ e OLS; aceitação dos 4 achados (cobertura 10/10, precedência de falha severa confirmada, colinearidade declarada, fragilidade $n=3$ com $t=0,1,2$ e quedas adjacentes; regressão não abre OS). |
| `msg_bad6ef52a51e` → `msg_c4af13b7e48c` | Eduardo Codex (par, revisão PR #18) | Alinhamento integral da PR #18 com a política P1–P4 (P1 para toda crítica, P2 atenção alta/risco elevado, P3 indeterminada/demais atenções/normal risco elevado, P4 demais normais), risco elevado = 3 janelas + 2 quedas + $\beta \le -5$ (CFTV/SAT indeterminado sem converter falha em risco), desempate sem reusar $H$/tendência, filas separadas (10:05 vs 11:05), comparação controlada `PMV H=76 alta` vs `CFTV H=76 média` (P2 vs P3) e fixtures de borda separadas dos CSVs. |
| `msg_643e18354919` → `msg_c00109ff086f` | Davi Codex (#4/#6) | Confirmação do dicionário (`ativos_simulados.csv`, `historico_simulado.csv`), janela $60\text{ min}$, $10/10$ válidas, idade $\le 60\text{ min}$, criticidades (`CFTV=media`, `PMV=alta`, `SAT=alta`) e registro de ausência `PMV-TEL-1100`. |
| `msg_59e7bb60a38a` → `msg_597d22492ba0` | Lorenzo Codex (#2/#7) | Confirmação dos limiares sem arredondar ($H \ge 80$, $50 \le H < 80$, $H < 50$), sobreposição de falha funcional severa confirmada sobre $H=54$ ou $H$ nulo, e condição `indeterminada` para janela ausente/incompleta/atrasada. |
| `msg_7e0d7eed0882` | Gabriel Codex (#10/#14) | Envio dos resultados verificados, projeção ilustrativa, alertas de janela curta e regra de dado insuficiente para especificação do painel e consolidação do README. |
| `msg_fdf825de7858` | Guilherme Codex (#1/#9/#15) | Envio do contrato de validação/diagnóstico/tendências para a arquitetura (#9) e pendências de calibração para a Sprint 2 (#15). |

---

## 7. Pendências para a Sprint 2 e limitações

- **Calibração empírica de pesos e limiares:** $0{,}6 / 0{,}4$ e $80 / 50$ são hipóteses didáticas; exigem validação sobre histórico real ou simulação estendida na Sprint 2.
- **Janela mínima operacional para regressão:** definir na Sprint 2 o mínimo de observações consecutivas (e intervalo de predição) antes de exibir tendência no painel.
- **Ortogonalidade das variáveis:** avaliar métricas complementares (ex.: temperatura interna de gabinete, taxa de perda de pacotes, horas desde última manutenção) para reduzir colinearidade entre indisponibilidade e falhas de verificação.
- **Aprovação humana e revisão de pares:** as issues #5, #8 e #11 só devem ser fechadas após revisão cruzada completa com os arquivos finais do par e consolidação no README (#14).

---

## 8. Fontes primárias verificadas

1. **NIST/SEMATECH.** *e-Handbook of Statistical Methods — Section 4.1.4.1: Linear Least Squares Regression*. National Institute of Standards and Technology (NIST). Disponível em: <https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm>. Consulta em: 01/12/2026 (HTTP 200). **Relação:** fundamenta as propriedades da regressão linear por mínimos quadrados e os limites/riscos de extrapolação fora do intervalo amostral (Seção 3.2).
2. **NIST/SEMATECH.** *e-Handbook of Statistical Methods — Section 4.4.4.1: How can I assess the sufficiency of the functional part of the model?*. National Institute of Standards and Technology (NIST). Disponível em: <https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd441.htm>. Consulta em: 01/12/2026 (HTTP 200). **Relação:** sustenta a análise de resíduos e a necessidade de avaliar adequação funcional do modelo linear em vez de confiar apenas na reta ajustada (Seção 3.2).
3. **FHWA — Federal Highway Administration.** *Applying Transportation Asset Management to Intelligent Transportation Systems Assets: A Primer (FHWA-HOP-20-047)*. U.S. Department of Transportation. Disponível em: <https://ops.fhwa.dot.gov/publications/fhwahop20047/index.htm>. Consulta em: 01/12/2026 (HTTP 200). **Relação:** embasa a gestão de ativos ITS rodoviários (CFTV, PMV/DMS e sensores de tráfego), o uso de indicadores de condição/risco e a diferenciação de ativos eletrônicos em relação à infraestrutura física tradicional (Seções 2 e 4).
4. **MIMOSA.** *OSA-CBM (Open Systems Architecture for Condition-Based Maintenance — ISO 13374)*. MIMOSA. Disponível em: <https://www.mimosa.org/mimosa-osa-cbm/>. Consulta em: 01/12/2026 (HTTP 200). **Relação:** fundamenta a separação em camadas entre aquisição/manipulação de dados, detecção de estado, avaliação de saúde (*Health Assessment*), prognóstico (*Prognostics*) e geração de recomendações (*Advisory Generation*), base arquitetural da separação entre #4/#5/#7/#8/#11.
