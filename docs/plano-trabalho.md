# Divisão e plano de trabalho

**Equipe CMA · Enterprise Challenge Motiva.** Cada integrante tem três issues de pesquisa, análise ou integração. O nome identifica o projeto no GitHub. A conferência da equipe na atividade da FIAP está no [checklist](checklist_entrega.md).

| Integrante | RM | GitHub |
| --- | --- | --- |
| Guilherme Cardoso Bremenkamp | RM574229 | @bkampdev |
| Lorenzo Mendes Rocha | RM575361 | @Rocha0306 |
| Gabriel Gonzales | RM574746 | @ItsTheContext |
| Davi Coninck Cassaro | RM572772 | @daviconinck |
| Eduardo Backes Klauck | RM575889 | @BackesEdu |

| Issue | Responsável | Entrega |
|---|---|---|
| [#1](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/1) | @bkampdev | Confirmar escopo, aprofundamentos e rastreabilidade da Sprint 1 |
| [#2](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/2) | @Rocha0306 | Pesquisar equipamentos, falhas e impacto operacional |
| [#3](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/3) | @ItsTheContext | Analisar manutenção corretiva, preventiva e preditiva |
| [#4](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/4) | @daviconinck | Propor cadastro, histórico e organização dos dados do CMA |
| [#5](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/5) | @BackesEdu | Propor índice de saúde de 0 a 100 com exemplos calculados |
| [#6](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/6) | @daviconinck | Criar registros e cenários simulados coerentes |
| [#7](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/7) | @Rocha0306 | Definir diagnóstico e classificação normal, atenção e crítica |
| [#8](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/8) | @BackesEdu | Analisar tendências e limites da previsão de degradação |
| [#9](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/9) | @bkampdev | Propor arquitetura e diagrama do fluxo de informações |
| [#10](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/10) | @ItsTheContext | Especificar painel operacional e papel da IA |
| [#11](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/11) | @BackesEdu | Definir priorização por condição, risco e criticidade |
| [#12](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/12) | @Rocha0306 | Revisar fontes e coerência entre as três frentes |
| [#13](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/13) | @daviconinck | Conferir os cenários e a proposta de ponta a ponta |
| [#14](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/14) | @ItsTheContext | Consolidar o README central de pesquisa e proposta |
| [#15](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/15) | @bkampdev | Planejar Sprint 2 e conferir TXT, equipe e entrega final |

## Sequência de integração

Publicar e integrar uma PR por issue em ordem de #1 a #15. A preparação e a revisão dos rascunhos podem ocorrer em paralelo.

1. Definir o recorte (#1), pesquisar equipamentos e manutenção (#2 e #3) e assentar o contrato do cadastro e do histórico (#4).
2. Propor o índice de saúde (#5) com as entradas do conjunto sintético preparado em #6. Conferir as classificações (#7) e a série histórica (#8) sobre essas mesmas entradas.
3. Integrar o diagrama (#9) e a proposta de painel (#10). Cruzar suas interfaces com a política de priorização (#11), preparada em paralelo.
4. Conferir fontes e coerência (#12) e revisar a proposta de ponta a ponta sobre os arquivos integrados (#13).
5. Consolidar a pesquisa no README (#14) a partir dos resultados revisados, incluindo a síntese do plano da Sprint 2 já preparado. Integrar o plano detalhado e verificar README, imagem, TXT e pendências acadêmicas (#15).

## Matriz dos nove itens do README

| Item exigido | Issues | Evidência a conferir no README e nos arquivos de apoio |
| --- | --- | --- |
| 1. Nome e RMs | #1, #14, #15 | Equipe CMA e cinco nomes/RMs. A composição da atividade é conferida separadamente no FIAP ON. |
| 2. Problema e contexto | #2, #3, #14 | Problema da informação dispersa, efeitos da indisponibilidade e papel do CMA na manutenção. |
| 3. Três frentes e aprofundamentos | #1–#11, #14 | Frente 1 com A (CFTV, PMV e SAT). Frente 2 com A/C (registros e índice). Frente 3 com A/B/C (regras, tendência e arquitetura). Cada frente aborda também os seus temas gerais. |
| 4. Dados e indicadores | #4, #5, #6, #8 | Campos e unidades, janela, qualidade, entradas sintéticas, três índices reproduzíveis e série temporal do PMV. |
| 5. Diagrama do CMA | #9, #14 | SVG incorporado no README, PNG e fonte editável. Fluxo de entrada à recomendação e revisão humana. |
| 6. Diagnóstico, classificação e priorização | #7, #11 | Limiares e fronteiras, precedência de falha comprovada, caso com lacuna e ações justificadas. |
| 7. Painel operacional | #10, #14 | Série temporal, comparação de índices, localização fictícia, filtros e detalhe da recomendação. |
| 8. Análise computacional e IA | #4, #7, #8, #10 | Busca, ordenação, processamento por funções e regras, leitura de tendência e uso assistivo de IA. |
| 9. Plano da Sprint 02 | #15, #14 | Funcionalidades, dependências, sequência, tecnologias justificadas e critérios de aceite. |

As referências técnicas são reunidas ao final do README em #14 e verificadas em #12. A conferência de ponta a ponta em #13 acompanha os mesmos ativos do cadastro ao painel, com entradas, regras e resultado esperado. O [TXT e as etapas acadêmicas](checklist_entrega.md) são conferidos em #15.

## Revisão e integração

| Entrega | Revisão prevista nas issues |
| --- | --- |
| #1 Escopo | Gabriel e responsáveis pelas frentes |
| #2 Equipamentos e #7 Diagnóstico | Davi e Eduardo |
| #3 Manutenção e #13 Conferência | Lorenzo |
| #4 Dados e #10 Painel | Eduardo e Guilherme |
| #5 Índice e #6 Cenários | Davi e Lorenzo em #5, Eduardo e Lorenzo em #6 |
| #8 Tendências | Gabriel e Davi |
| #9 Arquitetura | Davi e Lorenzo |
| #11 Priorização | Lorenzo e Davi |
| #12 Fontes, #14 README e #15 Pacote | Gabriel e autores envolvidos em #12, Lorenzo e Davi em #14, Gabriel e Davi em #15 |

Gabriel consolida o README. Os autores registram versões conferidas, achados e correções na própria revisão. Guilherme confere o pacote publicado após a consolidação. As atribuições na tabela indicam quem deve participar da revisão.
