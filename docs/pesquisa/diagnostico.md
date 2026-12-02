# Diagnóstico operacional e ações de manutenção

Frentes 2 e 3 · Issue #7 · Regra proposta `diagnostico-v1`

O diagnóstico traduz evidências em condição **normal**, **atenção**, **crítica** ou **indeterminada**. `estado_operacional` registra a observação de campo ou de telemetria. A **qualidade do dado** informa se há janela elegível. O **índice de saúde** `H` resume a janela em pontos de 0 a 100. A **criticidade** vem do cadastro e depende do impacto da perda de função. O risco qualitativo e a **prioridade** orientam a ação com base na condição, no contexto e em evidências adicionais. Esses resultados são independentes na apresentação.

## Entradas e qualidade

- Vincular os eventos ao `ativo_id` do cadastro. Selecionar a janela de telemetria mais recente disponível na hora de avaliação, usando `data_hora` para o instante da observação e `registrado_em` para o momento em que a entrada ficou conhecida. A janela cobre os 60 min anteriores, com início aberto e fim incluído. Um alarme ou uma manutenção posterior só entra como evidência contextual.
- A janela termina em `data_hora` e dura 60 min. Está atual com idade de 0 a 60 min, inclusive. A janela deve ter 10 verificações previstas e 10 válidas, com `0 ≤ verificacoes_falhas ≤ verificacoes_validas ≤ verificacoes_previstas` e `0 ≤ indisponibilidade_min ≤ 60`. Um teste válido pode retornar falha funcional. A tentativa que ficou sem observação devido ao canal de coleta não conta como teste válido nem como falha funcional medida.
- Campo vazio significa dado ausente. Zero significa medição registrada. Sem janela atual, completa e consistente, publicar `H` nulo, indicar a causa da insuficiência e manter a última janela válida como histórico datado. Uma janela mais nova rejeitada e vinculável ao ativo e ao fechamento sinaliza inconsistência, com `H` nulo. Se uma duplicata divergir de uma janela já aceita no mesmo fechamento, preservar a versão aceita e registrar o conflito. Uma amostra recém recebida pode estar desatualizada pela idade de `data_hora`.
- Na janela elegível, `H = 100 − (0,6 × (100 × indisponibilidade_min/60) + 0,4 × (100 × verificacoes_falhas/verificacoes_validas))`. Minutos medem duração de perda funcional e testes falhos medem verificações com saída fora do esperado. As duas medidas podem refletir o mesmo incidente. Os pesos expressam a maior relevância dada à duração nesta proposta e não calibram probabilidade de falha.

## Ordem das regras

| Ordem | Evidência ou condição avaliada | Resultado | Motivo exibido |
| --- | --- | --- | --- |
| 1 | Perda da função essencial ou saída severamente incorreta, confirmada por inspeção atual e direta. | **Crítica**, mesmo com `H` nulo ou acima do corte crítico. | Qual função falhou, teste que a confirmou e `evento_id`. |
| 2 | Sem confirmação do passo 1 e sem janela elegível. | **Indeterminada**, sinalizada como dados insuficientes, com `H` nulo. | Identificar ausência, janela incompleta, desatualização ou inconsistência. |
| 3 | Janela elegível e `0 ≤ H < 50`. | **Crítica**. | Índice abaixo de 50 e componentes da penalidade. |
| 4 | Janela elegível e `50 ≤ H < 80`. | **Atenção**. | Índice na faixa de degradação. |
| 5 | Janela elegível e `80 ≤ H ≤ 100`. | **Normal**. | Evidência funcional agregada dentro dos critérios da janela. |

Comparar `H` antes de arredondar. Assim, 50 entra em atenção e 80 entra em normal. Pesos, janelas e cortes são hipóteses da Sprint 1. O PER da Nova 364 distingue a indisponibilidade individual do desempenho mensal do conjunto. Isso fundamenta registrar duração e explicitar a unidade de análise. A adoção dos critérios do CMA exigiria validação por tipo, trecho e capacidade de observação. [ANTT, §3.4.12](#fontes-consultadas).

Para o passo 1, usar uma inspeção `FALHA_FUNCIONAL_CONFIRMADA` com `evento_id`, origem, hora de observação, função testada e saída esperada e observada. A confirmação é independente do sinal de conectividade e comprova a perda funcional. A inspeção deve estar conhecida na hora da avaliação, ter idade de até 60 min e permanecer aplicável. Uma verificação posterior que demonstre restabelecimento da função encerra a precedência. Registro de reparo sem teste posterior exige nova verificação. Perda de comunicação isolada, evento sem prova direta e ausência de alarmes ficam como contexto. A condição crítica confirmada convive com o rótulo de dados insuficientes quando a janela segue inelegível. Quando a janela é elegível, preservar seu `H` e explicitar qualquer divergência entre a janela e a inspeção, com os IDs de ambas.

## Recomendação e registro

| Prioridade | Critério em ordem de aplicação | Ação indicada |
| --- | --- | --- |
| P1 | Crítica. | Priorizar atendimento e confirmar com o CCO a resposta operacional. |
| P2 | Atenção com criticidade alta ou risco qualitativo elevado. | Programar manutenção e avaliar a janela de intervenção. |
| P3 | Demais atenções, indeterminada ou normal com risco qualitativo elevado. | Inspecionar. Em condição indeterminada, verificar o canal, coletar prova funcional e avisar o CCO se a criticidade for alta. |
| P4 | Demais normais. | Monitorar e manter a rotina aplicável ao ativo. |

A política detalhada de ordenação fica na frente #11. Na hipótese didática de risco elevado, a série reúne três janelas consecutivas e comparáveis, duas quedas sucessivas e inclinação menor ou igual a −5 pontos por hora. Uma observação já consumida pela regra crítica fica na justificativa da decisão, sem novo incremento de risco pelo mesmo evento. A contagem de alarmes serve para consultar e contextualizar ocorrências. [NIST/SEMATECH e FHWA](#fontes-consultadas).

O fluxo de arquitetura recebe cadastro e eventos, valida qualidade, calcula `H` quando possível, aplica a regra e encaminha a condição à priorização. Registrar `ativo_id`, data/hora de avaliação, referências dos eventos, idade e qualidade da janela, `H` quando disponível, versão da regra, condição, motivo, criticidade cadastrada, evidência adicional quando usada, prioridade e ação. O painel mostra esses elementos e distingue recomendação do sistema da decisão humana registrada pelo CCO ou pela manutenção.

Para processar uma avaliação, percorrer uma vez os ativos do cadastro. Para cada ativo, consultar seu histórico de eventos conhecidos no corte, selecionar a janela e chamar a função de qualidade. Calcular o índice só quando a qualidade permite. Em seguida, percorrer as inspeções aplicáveis em ordem temporal, conferir se houve restabelecimento e aplicar a primeira linha correspondente da tabela de diagnóstico. A etapa seguinte recebe condição, motivo e referências de evidência e usa a política de prioridade. O laço é por ativo, permitindo registrar uma lacuna específica sem interromper os demais casos.

P1 exige confirmação operacional para encaminhar atendimento ou contingência. P2 exige confirmar o serviço e sua janela com a manutenção. P3 pede teste dirigido para resolver a dúvida, como imagem local e remota, mensagem efetivamente exibida ou passagem controlada com leitura local. P4 mantém acompanhamento rotineiro, sujeito a novos dados. O CCO ou a manutenção confirma a intervenção e registra quando e por que a recomendação foi aceita ou alterada.

## Cenários reproduzíveis

Os três casos principais usam as janelas encerradas em **30/11/2026 às 10:00, UTC−03:00**, avaliadas após o recebimento das entradas, às 10:05. Todos usam 10 testes válidos de 10 previstos. Os ativos e trechos são fictícios.

| Ativo e referência | Minutos / testes falhos | Cálculo de `H` | Condição e ação |
| --- | --- | --- | --- |
| `CFTV-SIM-01` · `CFTV-TEL-1000` | 0 / 0 | `100 − 0 = 100` | Normal, criticidade média, P4 monitorar. |
| `PMV-SIM-01` · `PMV-TEL-1000` | 12 / 3 | `100 − (0,6 × 20 + 0,4 × 30) = 76` | Atenção, criticidade alta, P2 programar manutenção. |
| `SAT-SIM-01` · `SAT-TEL-1000` e `SAT-INSP-1000` | 54 / 9 | `100 − (0,6 × 90 + 0,4 × 90) = 10` | Crítica, criticidade alta, P1 priorizar atendimento. A inspeção achou ausência de registro local numa passagem de teste com canal ativo. O único alarme `SAT-ALR-1000` dá contexto. |

**Perda de observabilidade.** Às 11:05, `PMV-TEL-1100` informa zero verificações válidas, minutos e falhas ausentes e `CANAL_SEM_RESPOSTA`. Sem teste direto da saída do painel, a condição é indeterminada, `H` é nulo e a ação é P3 com aviso ao CCO. `H = 76` pertence à janela histórica de 10:00. Se uma inspeção atual confirmar que o painel exibe uma instrução incompatível com uma interdição em vigor, o passo 1 leva a crítica/P1 mesmo sem `H`.

**Mudança entre a janela e a decisão.** Em um teste hipotético, a última janela de um PMV teve `H = 100`. Antes da avaliação, uma inspeção confirmou a exibição de orientação para seguir pela faixa interditada. O resultado é crítica/P1. O painel preserva o índice de 100, a hora da janela e o motivo da precedência com a hora da inspeção. Um SAT com zero veículos num período sem tráfego só recebe diagnóstico normal quando os demais critérios se cumprem, incluindo verificações funcionais válidas.

## Conferência das fronteiras

Os casos abaixo aplicam as regras aos CSVs e a variações hipotéticas. As linhas de corte usam 10/10 testes válidos quando a cobertura não é indicada.

| Caso | Entrada | Saída conferida |
| --- | --- | --- |
| Limite da faixa normal | 20 min sem função, zero testes falhos, 60 min de idade. | `H = 80`, normal. Com 21 min, `H = 79`, atenção. |
| Limite da faixa de atenção | 30 min sem função, cinco testes falhos, janela atual. | `H = 50`, atenção. Com 31 min, `H = 49`, crítica. |
| Janela inelegível | Idade de 60 min e 1 s, nove testes válidos ou número de falhas acima de testes válidos. | `H` nulo em cada variação. Sem confirmação funcional, condição indeterminada. |
| Inspeção sem janela elegível | Usar isoladamente a inspeção atual `SAT-INSP-1000` como teste do ramo de precedência. | Crítica com `H` nulo e qualidade da janela insuficiente. |
| Criticidades distintas | Em duas avaliações controladas com `H = 76`, sem falha severa confirmada, variar a criticidade entre baixa e alta. | Atenção em ambas. A criticidade pode alterar a prioridade. |
| Alarmes como contexto | Janela válida com `H = 100`, alarmes não críticos e sem perda confirmada de função. | Normal, inclusive se houver muitos alarmes. |

## Fontes consultadas

Fontes consultadas em 01/12/2026.

- Agência Nacional de Transportes Terrestres. *Programa de Exploração da Rodovia, Nova 364, volume I*, § 3.4.12, anexo da concessão de 2025. Distingue indisponibilidade de cada equipamento e desempenho mensal do conjunto. [PER, p. 96](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/@@download/file#page=96).
- NIST/SEMATECH. *e-Handbook of Statistical Methods*, § 4.1.4.1. Fundamenta o ajuste linear e seus limites. Os critérios de triagem são hipóteses do CMA. [Linear Least Squares Regression](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm).
- Federal Highway Administration. *Risk-Based Transportation Asset Management*, relatório FHWA-HIF-12-035, junho de 2012, figura 1 e discussão de análise. Fundamenta considerar ocorrência e consequência ao avaliar riscos. [Relatório técnico](https://www.fhwa.dot.gov/asset/pubs/hif12035.pdf#page=14).
