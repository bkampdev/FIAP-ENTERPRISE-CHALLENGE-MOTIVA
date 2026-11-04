# Enterprise Challenge 2026 - Motiva + FIAP

## Equipe e estado da Sprint 1

**Nome provisório da equipe: Equipe CMA** — confirmar em #1.

**Estado: organização inicial.** Este README é a estrutura de trabalho da Sprint 1; as pesquisas, cálculos, diagramas e conclusões ainda serão produzidos e revisados nas issues. Não representa entrega acadêmica concluída nem sistema implementado.

| Integrante | RM | GitHub | Issues | Responsabilidade |
|---|---|---|---|---|
| Guilherme Cardoso Bremenkamp | RM574229 | @bkampdev | 1, 9, 15 | Escopo, arquitetura, Sprint 2 e entrega |
| Davi Coninck Cassaro | RM572772 | @daviconinck | 4, 6, 13 | Dados, cenários e validação |
| Lorenzo Mendes Rocha | RM575361 | @Rocha0306 | 2, 7, 12 | Equipamentos, diagnóstico e revisão das fontes |
| Eduardo Backes Klauck | RM575889 | @BackesEdu | 5, 8, 11 | Índice de saúde, tendências e priorização |
| Gabriel Gonzales | RM574746 | @ItsTheContext | 3, 10, 14 | Manutenção, painel/IA e README |

Nomes e RMs conferidos no README público do PBL Fase 1. A equipe planejada no GitHub ainda precisa ser confirmada na atividade atual da FIAP.

## Problema e contexto

O desafio proposto pela Motiva é transformar dados de condição de ativos rodoviários em recomendações de manutenção rastreáveis e orientadas por risco, por meio de um Centro Inteligente de Monitoramento de Ativos (CMA). O contexto inclui CFTV, PMV, SAT, estações meteorológicas e Callbox.

A pesquisa deverá explicar falhas, sinais observáveis, impacto operacional e as diferenças entre manutenção corretiva, preventiva e preditiva. Nenhum dado operacional real da Motiva foi recebido nesta organização inicial.

## Frente 1 - Contexto e problema

**Pesquisa pendente:** equipamentos, falhas, impacto e estratégias de manutenção (#2/#3).

Aprofundamento proposto: **A**, análise de pelo menos três tipos de equipamento, com função, problemas, dados monitoráveis e consequências de falha. A seleção será confirmada em #1.

## Frente 2 - Base técnica e organização dos dados

**Pesquisa pendente:** cadastro, histórico, registros, busca/ordenação e uso de funções/condicionais/repetições (#4/#6/#7).

Aprofundamentos propostos: **A**, estruturação com exemplos simulados, e **C**, índice de saúde de 0 a 100 demonstrado em três equipamentos (#5). O enunciado exige ao menos uma opção por frente; as escolhas adicionais são proposta da equipe.

## Dados e indicadores

A definir e justificar: identificação, tipo, localização demonstrativa, estado operacional, observações/alarmes, manutenção, criticidade, qualidade do dado e índice de saúde. Fórmula, pesos, unidades e limites serão documentados em #4/#5, sem apresentá-los como padrões oficiais da Motiva.

Dados ausentes não deverão significar ativo saudável. Condição, criticidade e prioridade serão tratadas separadamente.

## Frente 3 - Arquitetura e inteligência de decisão

**Proposta pendente:** aquisição/organização de dados, indicadores, diagnóstico, risco, prioridades e apresentação (#7/#9/#11).

Aprofundamentos propostos: **A**, regras de diagnóstico e priorização, e **C**, arquitetura da solução. A análise de tendências de #8 apoia o painel; aprofundamento adicional B com regressão será confirmado pela equipe, sem obrigatoriedade de código.

## Diagrama da arquitetura

A produzir na issue #9, com fonte editável e imagem exportada para `docs/diagramas/`. O README final deverá incorporar a imagem; diagrama meramente citado ou Mermaid textual isolado não substitui essa entrega.

## Diagnóstico, classificação e priorização

A definir em #7/#11: variáveis, regras para normal/atenção/crítica, combinação com criticidade/risco, desempates e ações de monitorar, inspecionar, programar manutenção e priorizar atendimento. Os exemplos usarão os registros sintéticos de #6.

## Painel operacional

A proposta #10 deverá incluir gráficos de tendências, comparação de índices de saúde e localização dos ativos, além de filtros, justificativas das recomendações e sinalização de dados insuficientes. Esta Sprint não exige painel implementado.

## Análise computacional e Inteligência Artificial

A detalhar em #10: como dados, estruturas, regras e análise de tendências apoiam decisões, e como a IA pode contribuir com supervisão humana e limitações claras. IA pode apoiar a pesquisa, mas fontes e conclusões precisam ser verificadas e compreendidas pelos autores.

## Plano para a Sprint 02

A produzir em #15 e consolidar aqui: funcionalidades, sequência, dependências e tecnologias justificadas. Desenvolvimento funcional pertence ao planejamento futuro; experimentos opcionais não substituem a pesquisa da Sprint 1.

## Organização e entrega

- [Plano e divisão das 15 issues](docs/plano-trabalho.md).
- [Requisitos conferidos e trechos da aula](docs/requisitos.md).
- [Escopo proposto](docs/escopo.md).
- [Como contribuir](CONTRIBUTING.md).
- [Checklist da entrega](docs/checklist_entrega.md).
- [Arquivo TXT com o link do repositório](repositorio_github.txt).

**Prazo oficial: 02/12/2026 às 23h59 (America/Sao_Paulo), durante a Fase 4.** A entrega desta Sprint é o `.TXT` com a URL do GitHub e um README completo no repositório. Código funcional e PDF não são exigidos neste enunciado.

Na consulta inicial de 04/11/2026: entrega pendente; Grupo 16 com apenas Guilherme visível. Regularizar a equipe em #15. O portal avisa que a nota do Challenge depende de apresentação do Pitch presencial; o envio do TXT não comprova essa etapa.

## Referências

Fontes consultadas para organizar este repositório (não constituem ainda a pesquisa técnica):

1. FIAP. [Enterprise Challenge - Sprint 1 - Motiva](https://on.fiap.com.br/mod/assign/view.php?id=684159). Consulta em 04/11/2026. Enunciado e prazo.
2. FIAP. Reunião de dúvidas de 28/10/2026, transcrição disponibilizada localmente pelo integrante. Trechos 00:17:14–00:20:57 e 00:26:06–00:26:23. Apoio para cronograma e distinção das atividades; reconhecimento automático pode conter erros.
3. Equipe PBL. [README da Fase 1](https://github.com/bkampdev/FIAP-PBL-FASE-1/blob/main/README.md). Consulta em 04/11/2026. Identificação dos integrantes e RMs.

As referências técnicas verificadas de cada pesquisa deverão ser reunidas ao final deste README em #14.
