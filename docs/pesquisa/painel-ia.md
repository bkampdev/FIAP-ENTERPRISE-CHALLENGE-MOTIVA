# Painel operacional e uso de IA no CMA

Proposta para a Sprint 02. O operador investiga um sinal e encaminha a triagem. A equipe de manutenção verifica a causa, planeja a intervenção e registra o resultado. O gestor compara condição, impacto potencial e cobertura de dados para distribuir a capacidade de atendimento.

## Funcionalidades e visualizações

| Ordem | Visualização ou interação | Fonte, unidade e atualização | Decisão apoiada |
|---|---|---|---|
| 1 | Fila de recomendações com busca por `ativo_id`. Cada item abre o histórico e as evidências. | Saída do diagnóstico e da priorização, cadastro e histórico. Exibe condição, qualidade, criticidade e prioridade por extenso. Atualiza após importação ou reavaliação da idade. | Decidir quais funções e registros investigar primeiro, inclusive em ativos críticos sem telemetria. |
| 2 | Série temporal de um ativo, com valores em pontos, horários com fuso, lacunas explícitas e eventos de manutenção destacados conforme o histórico. | Janelas de telemetria de 60 min e índice H de 0 a 100. Novo ponto a cada janela válida. Alarmes e intervenções entram com o horário do evento, separados da série de H. | Distinguir queda persistente, lacuna de coleta e mudança após intervenção. |
| 3 | Comparação por barras ou tabela, com escala comum de 0 a 100, corte selecionado e contagem com índice sobre total filtrado. | Um H por ativo no mesmo corte, com a mesma janela e versão do cálculo. Atualiza com a mudança de corte ou chegada de dados elegíveis. | Comparar a condição observada e abrir a justificativa da prioridade, que também considera impacto e risco qualitativo. |
| 4 | Esquema linear da rodovia fictícia SIM-01, com tabela equivalente e seleção por ativo. | `rodovia_simulada`, `trecho_simulado` e `km_simulado`, em km. CFTV-SIM-01 em Alfa km 12, PMV-SIM-01 em Beta km 28 e SAT-SIM-01 em Gama km 43. A posição depende do cadastro e o estado depende do corte selecionado. | Localizar os registros do mesmo trecho e entender a distribuição de prioridades. A escala demonstra referência linear fictícia. |

O operador filtra por período ou corte, tipo, trecho, condição, criticidade, qualidade e prioridade. Filtros combinados restringem a mesma seleção nas vistas. A lista informa quantos ativos atendem ao filtro e mantém **Indeterminada** como condição selecionável. Rótulos, símbolos e tabela transmitem as mesmas informações que a cor. O esquema SIM-01 usa trechos e quilômetros sintéticos, sem GPS. [W3C, WCAG 2.2, critério 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).

## Atualidade e ausência

Exibir o horário de encerramento da janela (`data_hora`), o recebimento (`registrado_em`), a hora de avaliação, a idade em minutos e as verificações válidas sobre as previstas. Uma janela atual no cenário tem até 60 min de idade inclusive e precisa ter 10 de 10 verificações válidas e os demais campos necessários para obter H. Ao passar do limite, exibir **Desatualizado**. Identificar também janela ausente, dados incompletos e registros inconsistentes. A comparação mostra **Sem índice** para H nulo, mantendo a linha do ativo e a qualidade. Um H igual a zero, quando calculado, aparece como valor observado. Se existir H anterior, apresentá-lo sob **Último índice válido**, com horário e idade, fora do corte atual. A série interrompe a linha na lacuna.

Em 30/11/2026 às 10h05 (UTC−03:00), as janelas encerradas às 10h00 produzem H=100, 76 e 10 para CFTV, PMV e SAT, respectivamente. Para o PMV, a série mostra 94 às 08h00, 86 às 09h00 e 76 às 10h00. Em 11h05, `PMV-TEL-1100` é uma janela incompleta. O gráfico preserva a lacuna às 11h00 e o último valor histórico, 76 às 10h00, aparece com 65 min de idade. Evidência funcional independente, atual e confirmada pode sustentar condição **Crítica** mesmo quando H está indisponível. Sem essa evidência e com dados insuficientes, a condição é **Indeterminada** e a recomendação orienta a verificar a coleta e a função do ativo.

## Justificativa e supervisão

Cada recomendação deve guardar identificador próprio, `ativo_id`, `evento_id` das entradas, janela, dado de origem, versão do índice e da regra, hora de avaliação, H opcional, condição, qualidade e motivo, criticidade, risco qualitativo, prioridade e ação proposta. No detalhe, o operador confere a evidência, a regra aplicada e os motivos. No SAT do cenário principal, a linha `SAT-TEL-1000` sustenta o cálculo e `SAT-ALR-1000` registra a falha funcional atual confirmada na simulação. Criticidade alta ajuda a explicar a urgência. A frequência de alarmes fica disponível como contexto.

O responsável pode confirmar, ajustar ou rejeitar a recomendação. A decisão registra ação aprovada, autor, horário, justificativa e evidências adicionais como evento separado, ligado à recomendação original. A confirmação de triagem registra a decisão, e a execução e a recuperação são registradas posteriormente pela manutenção. O histórico conserva a condição observada e a recomendação que existiam na hora da decisão.

## Computação e IA

1. **Análise computacional.** Validar horários, cobertura e domínios, percorrer janelas por ativo, calcular H com uma função versionada, aplicar condicionais de diagnóstico e ordenar a fila pela política de prioridade. O painel consulta a mesma saída que alimenta a justificativa. Registros, horários e versões permitem reproduzir a recomendação.
2. **Análise estatística.** A inclinação de uma reta simples descreve o comportamento do índice no tempo. Exibir amostra, horizonte e valores observados junto ao ajuste. O caso do PMV ilustra −9 pontos por hora em três janelas. Um ajuste didático com três pontos tem alcance exploratório. Intervenções, regimes distintos, dados faltantes e valores extremos exigem análise. [NIST/SEMATECH, *Linear Least Squares Regression*](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm).
3. **IA como apoio futuro.** Uma função opcional pode resumir a justificativa ou sugerir hipóteses rotuladas para investigar. Usar dados autorizados, apontar para o registro que sustenta cada afirmação e indicar quando faltam evidências. A saída original das regras continua disponível. O operador confere a hipótese antes de ajustar uma decisão. Aí o painel registra a decisão humana e o motivo. Um modelo de anomalias ou previsão de falhas exige histórico suficiente, avaliação temporal por tipo de ativo, comparação com referência simples, registro de falsos alertas e falhas omitidas, além de acompanhamento após mudanças na operação. Integrações de atuação em campo ficam fora do protótipo documental. [NIST, *AI RMF 1.0*, §§ 3 e 5](https://doi.org/10.6028/NIST.AI.100-1).

## Referências

- World Wide Web Consortium. *Understanding Success Criterion 1.4.1: Use of Color*, WCAG 2.2. Consulta em 01/12/2026. Apoia rótulos e símbolos além da cor nas vistas. [Critério do W3C](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
- NIST/SEMATECH. *e-Handbook of Statistical Methods*, § 4.1.4.1, *Linear Least Squares Regression*. Consulta em 01/12/2026. Fundamenta o ajuste e as limitações de uma reta frente a extrapolação e valores extremos. [Manual de estatística](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm).
- National Institute of Standards and Technology. *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, janeiro de 2023, §§ 3 e 5. Consulta em 01/12/2026. Fundamenta validade, transparência, gestão de risco e responsabilidades de supervisão. [NIST AI 100-1](https://doi.org/10.6028/NIST.AI.100-1).
