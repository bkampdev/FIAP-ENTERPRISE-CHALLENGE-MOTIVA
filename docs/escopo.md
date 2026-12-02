# Escopo da Sprint 1

A **Equipe CMA** propõe um Centro Inteligente de Monitoramento de Ativos Rodoviários para o Enterprise Challenge Motiva. A pesquisa investiga como transformar registros dispersos de condição, alarmes e manutenção em recomendações que o operador possa conferir e ordenar pelo impacto operacional. Equipe CMA é o nome usado no repositório. O envio da Sprint 1 foi confirmado pelo responsável em 02/12/2026. [Requisitos](requisitos.md) · [Equipe e matriz de entrega](plano-trabalho.md)

A entrega desta Sprint consiste no TXT com a URL e no README central com pesquisa e proposta. Experimentos de código são opcionais. O recorte demonstrativo usa três ativos fictícios da rodovia SIM-01 e localização por trecho e quilômetro. Os exemplos e critérios são didáticos. A validação de desempenho em operação depende de dados autorizados e representativos.

## Três frentes de pesquisa

| Frente | Temas gerais | Aprofundamentos adotados |
| --- | --- | --- |
| 1. Contexto e problema | Relacionar função, sinais de falha e efeito na operação. Explicar corretiva, preventiva e preditiva pelo gatilho e pelos dados usados. | **A. Equipamentos rodoviários.** Comparar CFTV, PMV e SAT. A câmera apoia a observação, o painel comunica aos usuários e o SAT mede tráfego. Essas funções mostram por que perder observação, comunicação com motoristas ou medição gera efeitos operacionais distintos. |
| 2. Base técnica e dados | Definir cadastro e histórico, consulta por chave, filtro, ordenação e processamento por funções, condições e iteração. | **A. Estruturação dos dados** e **C. Índice de saúde.** O cadastro fixa a identidade e o contexto do ativo. O histórico acompanha janelas, ocorrências e manutenção. O índice 0–100 permite repetir o cálculo para os três ativos e localizar quais entradas explicam a pontuação. |
| 3. Arquitetura e inteligência de decisão | Explicar o fluxo da aquisição ao painel e combinar condição, risco e criticidade para recomendar ações. O painel inclui tendências, comparação e localização. | **A. Regras de diagnóstico e priorização**, **B. Tendências** e **C. Arquitetura.** Regras reproduzíveis ligam cada evidência à recomendação. O ajuste linear exemplifica a leitura de uma série curta do PMV e seus limites. A imagem mostra os pontos de validação, decisão e revisão. |

## Recorte comum

| Ativo sintético | Função analisada | Local demonstrativo |
| --- | --- | --- |
| `CFTV-SIM-01` | Observação visual da rodovia | SIM-01, trecho Alfa, km 12 |
| `PMV-SIM-01` | Comunicação de mensagens variáveis aos usuários | SIM-01, trecho Beta, km 28 |
| `SAT-SIM-01` | Coleta de dados de tráfego | SIM-01, trecho Gama, km 43 |

- **Estado operacional** descreve o funcionamento observado. **Qualidade** descreve completude, validade e atualidade das evidências.
- **Índice de saúde** sintetiza os sinais elegíveis da janela. A condição **normal**, **atenção** ou **crítica** vem das regras de diagnóstico. Uma falha funcional atual comprovada pode indicar condição crítica com índice indisponível. Quando as evidências são insuficientes, a condição é indeterminada e o último estado válido permanece datado como histórico.
- **Risco de falha** é uma avaliação qualitativa. **Criticidade operacional** representa o impacto da indisponibilidade daquele ativo em seu contexto. **Prioridade** é a ordem recomendada de atendimento e registra o motivo da ação.
