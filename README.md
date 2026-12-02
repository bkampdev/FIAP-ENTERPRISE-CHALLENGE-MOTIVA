# Centro Inteligente de Monitoramento de Ativos

Enterprise Challenge 2026 · Motiva + FIAP · Sprint 1

Esta proposta descreve como o CMA reúne registros de equipamentos rodoviários, avalia a condição de cada ativo e fundamenta prioridades de manutenção. Dados, localizações e resultados dos cenários são sintéticos. Os pesos, limites e escolhas de arquitetura são hipóteses para o protótipo da Sprint 02.

## 1. Equipe CMA

| Integrante | RM | GitHub | Responsabilidade |
|---|---|---|---|
| Guilherme Cardoso Bremenkamp | RM574229 | @bkampdev | Escopo, arquitetura, Sprint 02 e entrega |
| Davi Coninck Cassaro | RM572772 | @daviconinck | Dados, cenários e validação |
| Lorenzo Mendes Rocha | RM575361 | @Rocha0306 | Equipamentos, diagnóstico e revisão das fontes |
| Eduardo Backes Klauck | RM575889 | @BackesEdu | Índice de saúde, tendência e priorização |
| Gabriel Gonzales | RM574746 | @ItsTheContext | Manutenção, painel, IA e consolidação |

## 2. Problema e contexto

Quando cadastro, alarmes, verificações funcionais e intervenções estão espalhados em sistemas e planilhas, fica difícil responder qual função foi afetada, com que evidência e qual atendimento tem maior urgência. Um enlace instável pode gerar vários alarmes e impedir a observação do ativo. Um único teste de campo pode demonstrar uma perda funcional relevante. O CMA organiza essas evidências por ativo e horário e registra a regra que sustenta a recomendação de manutenção. [Enunciado do Enterprise Challenge](https://on.fiap.com.br/mod/assign/view.php?id=684159).

## 3. Resultados das três frentes

### Frente 1 · Contexto e problema

**Aprofundamento A — análise de três tipos de equipamento.** O recorte integra observação em vídeo, comunicação com motoristas e medição do fluxo. A Carta de Serviços da Motiva AutoBAn descreve o monitoramento por câmeras pelo CCO e o uso de PMVs para informar ocorrências. Estações meteorológicas e callboxes fazem parte do contexto rodoviário e ficam para uma extensão do cadastro. [Motiva AutoBAn, *Carta de Serviços ao Usuário*](https://rodovias.motiva.com.br/content/dam/conteudo-multicanal/rodovias/conteudo/pt/midia/autoban/carta-aos-usuarios/CARTA%20DE%20SERVI%C3%87OS%20AO%20USU%C3%81RIO%20-%20Atualizada_jan_2026.pdf#page=6).

| Equipamento e função | Sinal observável e verificação | Consequência da perda de função |
|---|---|---|
| **CFTV** — permite acompanhar o trecho em vídeo e verificar ocorrências a distância. | Imagem congelada, ausente ou ilegível. Conferir se chegam quadros atuais, se o enlace responde e se há imagem no ponto de origem. | Diminui a cobertura visual para confirmar incidentes e mobilizar equipes. |
| **PMV** — informa os usuários sobre ocorrências e orientações de tráfego. | Comando sem confirmação ou mensagem ilegível. Comparar conteúdo enviado e exibido e verificar alimentação, comunicação e módulos do painel. | Reduz a capacidade de orientar motoristas com antecedência. |
| **SAT** — coleta medidas do fluxo, como contagem e velocidade conforme o detector. | Medições faltantes ou incompatíveis com verificação independente. Conferir presença de veículos, sensor, alimentação e transmissão. | Reduz a visibilidade sobre volume e condições do tráfego naquele ponto. |

As funções são documentadas pela ANTT, no PER da Nova 364, §§ 3.4.2.2 para SAT, 3.4.2.4 para CFTV e 3.4.2.5 para PMV fixo. Os testes acima são exemplos de verificação propostos para o CMA e dependem do equipamento disponível. Confirmar função, alimentação e enlace ajuda a distinguir falha interna, falha de comunicação e evento externo. [ANTT, PER Nova 364, vol. 1](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/@@download/file) · [FHWA, guia de manutenção de sistemas de gestão de tráfego](https://tmcpfs.ops.fhwa.dot.gov/cfprojects/uploaded_files/Guidelines%20for%20TMS%20Maintenance.pdf).

| Estratégia | Gatilho | Aplicação e limite |
|---|---|---|
| Corretiva | Falha funcional confirmada. | Restaurar a contagem de um SAT e verificar a recuperação. O prazo de reparo pode reduzir a cobertura do trecho. |
| Preventiva programada | Intervalo de calendário ou uso. | Inspecionar vedação e conectores de um CFTV conforme o plano. O intervalo pode antecipar uma intervenção ou deixar falhas entre inspeções. |
| Preditiva | Estimativa de agravamento em um horizonte de tempo, a partir de histórico comparável. | Investigar a piora observada no PMV e avaliar se a projeção antecipa uma perda de função. O uso em manutenção exige confirmação do sinal e validação da relação com falhas. |

O CMA combina as três estratégias. A medição contínua permite investigar sinais antes de uma perda completa de função, manter rotinas previstas e encaminhar falhas confirmadas. O impacto depende da duração, do trecho e da cobertura alternativa. A relação entre o sinal e falhas futuras precisaria ser validada com histórico representativo. [DOE/FEMP, guia de manutenção, §§ 5.2–5.4](https://www.energy.gov/sites/default/files/2020/04/f74/omguide_complete_w-eo-disclaimer.pdf) · [Análise de manutenção](docs/pesquisa/manutencao.md).

O caso do SAT usa um laço indutivo como exemplo. Contagem zero pode ocorrer em uma faixa sem tráfego. Para associá-la a falha, a inspeção no cenário observa uma passagem de teste com o canal ativo e verifica que o coletor local não registrou o veículo. [Pesquisa de equipamentos e falhas](docs/pesquisa/equipamentos.md) · [FHWA, *Traffic Detector Handbook*, vol. II, cap. 6](https://www.fhwa.dot.gov/publications/research/operations/its/06139/chapt6.cfm).

### Frente 2 · Dados e análise computacional

**Aprofundamentos A e C — estruturação dos registros e índice de saúde.** O cadastro usa um identificador por ativo. O histórico registra telemetria, alarme, inspeção ou manutenção com identificador de evento e vínculo ao ativo. O desenho permite comparar janelas sucessivas, recuperar a origem de uma recomendação e repetir o cálculo. A seção 4 aplica o índice aos três ativos.

Para os exemplos em memória, um dicionário por `ativo_id` atende buscas diretas e listas de eventos por ativo permitem filtrar por intervalo. Busca sequencial atende listas pequenas e filtros de múltiplos critérios. Um histórico ordenado por horário permite busca binária por limite de período, desde que a ordenação seja mantida. Ordenar por data de observação reconstrói a série ainda que a importação ocorra em outra ordem. Na fila, a ordenação usa a política de prioridade, com critérios reproduzíveis. Funções recebem cadastro, janela, evidências e corte de avaliação, retornando resultado e motivo. Laços percorrem os ativos e suas janelas. Condicionais validam a cobertura, calculam H quando elegível e aplicam as regras da seção 6.

Uma nova coleta acrescenta eventos. A reimportação de um registro idêntico preserva o histórico e conflitos identificáveis ficam disponíveis para revisão. Os CSVs usam cabeçalho e vírgula. [Dicionário e regras de consulta](docs/pesquisa/dados.md) · [Cadastro sintético](dados/ativos_simulados.csv) · [Histórico sintético](dados/historico_simulado.csv).

### Frente 3 · Arquitetura e inteligência de decisão

**Aprofundamentos A, B e C — regras, tendência e arquitetura.** As regras combinam condição observada, sinais de deterioração e impacto operacional. Para o PMV, três janelas consecutivas com H de 94, 86 e 76 descrevem a piora observada. O ajuste por mínimos quadrados usa `t = 0, 1, 2` horas desde 08h00 e estima `H(t) ≈ 94,33 − 9t`. A inclinação é de −9 pontos por hora e a projeção ilustrativa para uma hora depois é 67,33. A janela incompleta das 11h00 permanece sem H observado. Uma série de três pontos permite discutir uma tendência em um cenário controlado. Aplicar previsão a decisões de campo exige validação temporal, avaliação de erros e dados operacionais representativos. [NIST/SEMATECH, *Linear Least Squares Regression*](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm).

O exemplo usa três janelas comparáveis sob a mesma versão de cálculo e adota uma hora de horizonte para a projeção. A reta minimiza os quadrados das diferenças entre o índice observado e o ajustado. O ponto às 11h00 na projeção aparece separado da série observada. [Cálculo e limites da tendência](docs/pesquisa/tendencias.md) · [NIST/SEMATECH, *Least Squares*](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd431.htm).

## 4. Dados e indicadores

| Grupo | Campos essenciais e uso |
|---|---|
| Cadastro | `ativo_id`, tipo, rodovia, trecho e km fictícios, criticidade justificada e origem. A criticidade representa o impacto operacional da perda de função. |
| Histórico | `evento_id`, `ativo_id`, `data_hora`, `registrado_em`, tipo e origem do evento, estado operacional observado, minutos de indisponibilidade confirmada, verificações previstas/válidas/falhas e código/descrição da ocorrência ou intervenção. |
| Avaliação e decisão | Hora de corte, entradas, versões do índice e das regras, qualidade, idade, H quando calculável, condição, risco qualitativo, criticidade e recomendação. A decisão humana é vinculada à avaliação. |

Os horários usam RFC 3339 com offset. Na telemetria, `data_hora` encerra a janela de 60 min e `registrado_em` indica quando ficou disponível. Na avaliação, entrarão apenas evidências já recebidas. Cada ativo tem 10 verificações funcionais previstas por janela. O valor em branco registra ausência e zero representa uma medição. A validação exige `0 ≤ falhas ≤ válidas ≤ previstas`, minutos indisponíveis entre 0 e 60 e cobertura 10/10 para calcular H. Para uso corrente, a janela precisa ter idade de 0 a 60 min inclusive. A taxa usa verificações funcionais, e alarmes, inspeções e manutenções ficam em registros próprios. [IETF, RFC 3339](https://www.rfc-editor.org/rfc/rfc3339).

**H = 100 − 0,6 × (100 × u/60) − 0,4 × (100 × f/v)**, em que `u` é o total de minutos de indisponibilidade funcional confirmada, `f` é a quantidade de verificações funcionais falhas e `v` é a quantidade de verificações válidas. Os termos normalizam tempo e falhas para 0–100 e dão maior peso ao tempo sem função. A escala descreve a janela e os pesos exigem calibração para uso operacional. A perda funcional confirmada determina a condição conforme a seção 6. O risco qualitativo da fila usa a tendência de janelas comparáveis, de modo que a evidência usada no diagnóstico entre uma única vez na decisão.

| Ativo e local fictício | Evento às 10h00 | u em min | Falhas/válidas | Conta em pontos | Condição | Criticidade | Ação proposta |
|---|---|---:|---:|---|---|---|---|
| CFTV-SIM-01 · Alfa km 12 | `CFTV-TEL-1000` | 0 | 0/10 | 100 − 0 − 0 = **100** | Normal | Média | P4 · Monitorar |
| PMV-SIM-01 · Beta km 28 | `PMV-TEL-1000` | 12 | 3/10 | 100 − 12 − 12 = **76** | Atenção | Alta | P2 · Programar manutenção |
| SAT-SIM-01 · Gama km 43 | `SAT-TEL-1000` | 54 | 9/10 | 100 − 54 − 36 = **10** | Crítica | Alta | P1 · Priorizar atendimento |

Corte sintético de 30/11/2026 às 10h05 (UTC−03:00), rodovia fictícia SIM-01. As três janelas têm cobertura 10/10. A inspeção `SAT-INSP-1000` confirma a perda funcional. O único alarme `SAT-ALR-1000` dá contexto.

No corte comum das 11h05, a janela `PMV-TEL-1100` tem 0/10 verificações válidas, com minutos e falhas ausentes (`CANAL_SEM_RESPOSTA`). O painel mantém a janela datada com qualidade **Ausente**, condição **Indeterminada**, H nulo e P3 para verificar a coleta e a função. A criticidade alta requer aviso ao Centro de Controle Operacional (CCO). O H de 76 pertence à janela histórica das 10h00, com 65 min de idade. Nesse mesmo corte, as janelas de CFTV e SAT e a inspeção `SAT-INSP-1000`, todas das 10h00, também têm 65 min de idade e superam o limite de atualidade de 60 min. CFTV e SAT ficam com qualidade **Desatualizada**, H nulo e condição **Indeterminada**, pois a base carece de evidência funcional mais recente. [Cenários e registros de referência](docs/pesquisa/cenarios.md).

A criticidade média do CFTV reflete a existência de cobertura visual parcial por outra câmera no cenário. O PMV e o SAT têm criticidade alta pela falta de alternativa equivalente no trecho. [Índice, unidades e elegibilidade](docs/pesquisa/indice-saude.md).

## 5. Arquitetura do CMA

O fluxo lê cadastro e histórico sintéticos, valida formato e vínculos e registra rejeições com motivo. A persistência mantém dados aceitos, qualidade, hora de chegada e histórico de intervenções. O processamento calcula índice e tendência quando elegíveis, aplica diagnóstico e gera recomendação com a versão da regra e os registros de evidência. A camada de consulta fornece o mesmo resultado para fila, gráficos e esquema de localização. A decisão humana fica registrada com o motivo e pode acrescentar evidências para nova avaliação.

![Arquitetura do CMA. A importação dos CSVs alimenta o histórico ou a quarentena. A qualidade determina a elegibilidade do índice. Inspeções funcionais sustentam o diagnóstico mesmo sem índice. Prioridade e motivo chegam ao painel e a decisão humana volta ao histórico.](docs/diagramas/arquitetura-cma.svg)

[Imagem PNG](docs/diagramas/arquitetura-cma.png) · [Fonte editável](docs/diagramas/arquitetura-cma.drawio) · [Responsabilidades das camadas](docs/diagramas/README.md) · [Escopo da Sprint 1](docs/escopo.md).

## 6. Diagnóstico, classificação e priorização de manutenção

1. Uma perda funcional severa, confirmada por inspeção ou teste direto já recebido com idade de até 60 min, sustenta condição **Crítica** inclusive se H estiver indisponível ou indicar outra faixa. Conservar H elegível e sinalizar a divergência com os IDs das evidências. Um teste posterior que comprove a recuperação encerra a precedência da inspeção de falha.
2. Com janela inelegível e sem confirmação funcional severa atual, a condição fica **Indeterminada**. Distinguir ausência, incompletude, inconsistência e desatualização. Perda isolada de comunicação pede confirmar a coleta e a função do ativo por outra fonte.
3. Com janela elegível e sem a precedência da inspeção, classificar pelo H bruto. **Normal** para `H ≥ 80`, **Atenção** para `50 ≤ H < 80` e **Crítica** para `H < 50`. Os valores de fronteira 80 e 50 entram em Normal e Atenção, respectivamente.

O risco qualitativo é **Elevado** se as três últimas janelas horárias do mesmo ativo forem consecutivas e comparáveis, houver duas quedas estritas sucessivas e a inclinação for de até −5 pontos/h. A série elegível sem esse padrão fica **Sem indício na série**. A falta de série elegível gera risco **Indeterminado**. Mudança de método, intervenção que altera a função ou lacuna interrompem a sequência comparável. O critério é uma hipótese didática de triagem. O PMV tem risco elevado no corte das 10h05 e os demais ativos têm risco indeterminado nessa avaliação.

| Primeira regra aplicável | Prioridade e ação |
|---|---|
| Condição crítica | **P1 · Priorizar atendimento** e confirmar o impacto com o CCO. |
| Condição de atenção com ao menos um critério adicional (criticidade alta ou risco elevado) | **P2 · Programar manutenção**, com janela acordada com a operação. |
| Condição indeterminada | **P3 · Inspecionar** a coleta e a função. Avisar o CCO se a criticidade for alta. |
| Demais casos de atenção ou condição normal com risco elevado | **P3 · Inspecionar** com teste direcionado. |
| Demais casos normais | **P4 · Monitorar** novas janelas. |

Ordenar por prioridade crescente, criticidade decrescente, abertura mais antiga da pendência e `ativo_id` em ordem lexical. No corte comum das 10h05, a ordem é SAT, PMV e CFTV. Em um exercício para isolar a criticidade, a janela histórica `CFTV-TEL-0900` e a janela `PMV-TEL-1000` têm H de 76. Avaliadas cinco minutos depois dos respectivos encerramentos e apenas com essas janelas, ambas têm condição de atenção e risco indeterminado. O CFTV ficaria em P3 pela criticidade média, e o PMV em P2 pela criticidade alta. O sistema guarda a regra aplicada e a justificativa. [Diagnóstico](docs/pesquisa/diagnostico.md) · [Priorização](docs/pesquisa/priorizacao.md) · [FHWA, *Risk-Based Transportation Asset Management*](https://www.fhwa.dot.gov/asset/pubs/hif12035.pdf#page=14).

## 7. Painel operacional

O operador abre a fila, filtra por período, tipo, condição, criticidade, qualidade, prioridade ou trecho e seleciona um ativo para ver a justificativa. A manutenção registra a ação escolhida. O gestor usa o corte e a cobertura de dados para interpretar as comparações.

- **Tendências.** Série de H por janela com hora, unidade, cobertura e eventos de manutenção. A série interrompe a linha quando o ponto é ausente. Uma estimativa, se exibida, tem traço e legenda próprios.
- **Comparação.** Barras ou tabela com H de 0 a 100 para o mesmo corte, duração e versão de cálculo. Exibir quantos ativos têm índice sobre o total filtrado. A linha **Sem índice** mostra causa e idade. O último válido aparece como histórico datado e separado do valor atual.
- **Localização.** Esquema linear SIM-01 com Alfa km 12, Beta km 28 e Gama km 43. Selecionar um marcador abre o ativo e sua evidência. O esquema usa referência fictícia de trecho e km e tem alternativa em tabela.

Condição e prioridade aparecem por extenso. O painel exibe hora do dado, hora de recebimento, cobertura e indicação textual de lacuna, desatualização ou inconsistência. Cada recomendação contém a ação, a versão de regra e os eventos que sustentam a decisão. Confirmar, ajustar ou rejeitar registra responsável, horário, motivo e evidências em evento vinculado. [W3C, WCAG 2.2, critério 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) · [Proposta detalhada do painel](docs/pesquisa/painel-ia.md).

## 8. Análise computacional e Inteligência Artificial

Validação, cálculo, diagnóstico e ordenação são passos determinísticos. Cada avaliação guarda os dados usados e a versão das regras para reprodução. A regressão simples acrescenta uma leitura da evolução do indicador. Seu resultado é exploratório e aparece com horizonte, quantidade de pontos e limitações.

Como apoio futuro, IA pode resumir evidências e sugerir hipóteses para inspeção, com origem e incerteza visíveis. O operador confere a hipótese e registra a decisão. Um modelo de previsão precisa de série histórica e falhas confirmadas, avaliação em períodos posteriores, comparação com referência simples e medição de falsos alertas e falhas omitidas. A trilha de evidências da recomendação e a autorização humana são necessárias para intervenções. [NIST, *AI RMF 1.0*](https://doi.org/10.6028/NIST.AI.100-1).

## 9. Plano para a Sprint 02

| Sequência | Funcionalidade | Tecnologia proposta e aceite |
|---|---|---|
| 1 | Importação e validação | Python e `csv` para leitura dos arquivos versionados. Conferir vínculos, duplicatas, cobertura, domínios, horários e rejeições com motivo. |
| 2 | Persistência e consulta | SQLite local para chaves e índices por ativo e data. Reimportação preserva a identidade dos eventos e a consulta retorna histórico ordenado. |
| 3 | Índice, tendência e diagnóstico | Funções Python independentes com `unittest` para reproduzir 100/76/10, a tendência do PMV e os casos de fronteira e ausência. Preservar condição crítica com evidência funcional mesmo sem H elegível. |
| 4 | Recomendação e auditoria | Tabela de decisão e registro da recomendação e da confirmação humana no SQLite. Cada ação pode ser rastreada aos eventos, regra e motivo. |
| 5 | Painel | Streamlit para demonstrar fila, gráficos, comparação e esquema linear fictício com um corte comum. A vista acessa a mesma decisão que o serviço de consulta. |
| 6 | Demonstração e validação integrada | Testar importação repetida, idade dos dados, cobertura, fila, decisão humana e rastreabilidade, usando dados e horário fixos. Incluir os três ativos, falha de comunicação, falha funcional confirmada e dados rejeitados. |

O protótipo local favorece a reprodução com CSV e testes. Uma etapa posterior exigiria acesso autorizado, validação de medições e critérios operacionais por tipo de ativo. [Validação documental dos cenários](docs/pesquisa/validacao-integrada.md) · [Documento de planejamento da Sprint 02](docs/plano-sprint-2.md).

A entrega acadêmica desta Sprint é o [TXT com a URL do repositório](repositorio_github.txt). Prazo registrado para 02/12/2026 às 23h59, horário de São Paulo. O [registro dos requisitos](docs/requisitos.md) distingue a documentação da Sprint 1, a confirmação no portal e a etapa de Pitch.

**Sprint 1 entregue:** o responsável confirmou o envio do TXT em 02/12/2026. O Pitch presencial é uma etapa posterior.

## Referências

- FIAP. *Enterprise Challenge, Sprint 1, Motiva*. Consulta registrada em 04/11/2026. Enunciado, nove itens, prazo e formato de entrega. [Atividade no FIAP ON](https://on.fiap.com.br/mod/assign/view.php?id=684159).
- FIAP. Aula de dúvidas de 28/10/2026. Trechos aproximados 00:11:37–00:12:06 e 00:20:47–00:20:57, consultados em 01/12/2026. Distinção entre Challenge, Global Solution e PBL, prazo do Challenge na Fase 4. [Registro dos requisitos e trechos](docs/requisitos.md).
- Equipe PBL. *README da Fase 1*. Consulta local em 01/12/2026. Identificação e RMs da equipe, conferidos também nos registros das Fases 2 e 3 e da Global Solution. [README da Fase 1](https://github.com/bkampdev/FIAP-PBL-FASE-1/blob/main/README.md).
- Motiva AutoBAn. *Carta de Serviços ao Usuário*, revisão de janeiro de 2026, §§ 3.6–3.7. Consulta em 01/12/2026. Função do PMV e monitoramento por câmeras no CCO. [Carta de serviços](https://rodovias.motiva.com.br/content/dam/conteudo-multicanal/rodovias/conteudo/pt/midia/autoban/carta-aos-usuarios/CARTA%20DE%20SERVI%C3%87OS%20AO%20USU%C3%81RIO%20-%20Atualizada_jan_2026.pdf#page=6).
- Agência Nacional de Transportes Terrestres. *Programa de Exploração da Rodovia*, Nova 364, vol. 1, § 3.4.2. Consulta em 01/12/2026. Funções e contexto de CFTV, PMV e SAT. [PER da Nova 364](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/@@download/file).
- Cary Vick e Roy Sumner. *Guidelines for Transportation Management Systems Maintenance Concept and Plans*, FHWA-OP-04-011, dezembro de 2002, capítulo 2 e apêndice B. Consulta em 01/12/2026. Funções e verificações dos equipamentos rodoviários. [Guia da FHWA](https://tmcpfs.ops.fhwa.dot.gov/cfprojects/uploaded_files/Guidelines%20for%20TMS%20Maintenance.pdf).
- Lawrence A. Klein, Milton K. Mills e David R. P. Gibson. *Traffic Detector Handbook*, 3ª edição, vol. II, FHWA-HRT-06-139, outubro de 2006, capítulo 6. Consulta em 01/12/2026. Modos de falha e verificação do laço indutivo. [Manual da FHWA](https://www.fhwa.dot.gov/publications/research/operations/its/06139/chapt6.cfm).
- U.S. Department of Energy, Federal Energy Management Program. *Operations & Maintenance Best Practices*, Release 3.0, 2010, §§ 5.2–5.4. Consulta em 01/12/2026. Comparação de estratégias de manutenção. [Guia do DOE/FEMP](https://www.energy.gov/sites/default/files/2020/04/f74/omguide_complete_w-eo-disclaimer.pdf).
- NIST/SEMATECH. *e-Handbook of Statistical Methods*, §§ 4.1.4.1 e 4.4.3.1. Consulta em 01/12/2026. Método de ajuste e limites da extrapolação. [Regressão linear](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm) · [Mínimos quadrados](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd431.htm).
- World Wide Web Consortium. *Understanding Success Criterion 1.4.1: Use of Color*, WCAG 2.2. Consulta em 01/12/2026. Acessibilidade por rótulos e símbolos junto à cor. [Critério do W3C](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
- National Institute of Standards and Technology. *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, 2023, §§ 3 e 5. Consulta em 01/12/2026. Transparência, validade, riscos e supervisão de sistemas de IA. [NIST AI 100-1](https://doi.org/10.6028/NIST.AI.100-1).
- G. Klyne e C. Newman. *RFC 3339: Date and Time on the Internet: Timestamps*, IETF, 2002. Consulta em 01/12/2026. Formato de instantes com offset. [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339).
- Federal Highway Administration. *Risk-Based Transportation Asset Management: Evaluating Threats, Capitalizing on Opportunities*, FHWA-HIF-12-035, 2012, figura 1. Consulta em 01/12/2026. Cadastro de riscos com evidência, consequência e tratamento. [Relatório técnico da FHWA](https://www.fhwa.dot.gov/asset/pubs/hif12035.pdf#page=14).
- Y. Shafranovich. *RFC 4180: Common Format and MIME Type for Comma-Separated Values (CSV) Files*, RFC Editor, 2005. Consulta em 01/12/2026. Formato das amostras tabulares. [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180.html#section-2).
- Python Software Foundation. Documentação de estruturas de dados, ordenação, `csv` e `unittest`. Consulta em 01/12/2026. Fundamenta consulta por chave, leitura tabular e testes do protótipo. [Estruturas](https://docs.python.org/3/tutorial/datastructures.html#dictionaries) · [Ordenação](https://docs.python.org/3/howto/sorting.html) · [CSV](https://docs.python.org/3/library/csv.html) · [Testes unitários](https://docs.python.org/3/library/unittest.html).
- SQLite. *Query Planning* e *Foreign Key Support*. Consulta em 01/12/2026. Índices, consultas ordenadas e integridade de vínculos. [Planejador de consultas](https://sqlite.org/queryplanner.html) · [Chaves estrangeiras](https://www.sqlite.org/foreignkeys.html).
- Streamlit. *Chart elements*. Consulta em 01/12/2026. Componentes de gráficos de linhas, barras e dispersão para a Sprint 02. [Documentação de gráficos](https://docs.streamlit.io/develop/api-reference/charts).

A [revisão de fontes](docs/pesquisa/fontes.md) relaciona as demais referências às afirmações verificadas nas três frentes.
