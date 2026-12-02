# Cadastro e histórico do CMA

A proposta da Frente 2 usa um cadastro por ativo e um histórico com várias ocorrências por ativo. O cadastro identifica o equipamento e seu impacto no trecho. O histórico guarda as observações que permitem conhecer a função do equipamento, a cobertura dos dados e a evolução no tempo. O índice, o diagnóstico e a prioridade são calculados em etapas distintas, com vínculo aos registros usados.

O recorte usa CFTV, PMV e SAT em uma rodovia fictícia. A localização é linear, por rodovia, trecho e marco quilométrico da simulação. Os marcos só fazem sentido no eixo demonstrativo SIM-01. As entradas e os limites são hipóteses do exercício.

## Cadastro

O cadastro demonstrativo usa `dados/ativos_simulados.csv`, previsto na [issue #6](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/6). Todos os campos da tabela são obrigatórios.

| Campo | Descrição | Tipo e unidade | Domínio | Origem | Exemplo |
| --- | --- | --- | --- | --- | --- |
| `ativo_id` | Identificador permanente do equipamento | Texto | Único, alfanumérico com hífens | Cadastro | `CFTV-SIM-01` |
| `tipo` | Função cadastrada | Enum | `CFTV`, `PMV`, `SAT` | Cadastro | `CFTV` |
| `rodovia_simulada` | Eixo de referência demonstrativo | Texto | `SIM-01` neste conjunto | Cenário fictício | `SIM-01` |
| `trecho_simulado` | Nome do trecho no eixo | Texto | Alfa, Beta ou Gama neste conjunto | Cenário fictício | `Alfa` |
| `km_simulado` | Marco linear ao longo da rodovia fictícia | Inteiro, km | Maior ou igual a zero | Cenário fictício | `12` |
| `criticidade` | Porte do impacto se a função ficar indisponível no contexto do trecho | Enum | `baixa`, `media`, `alta` | Avaliação cadastral do contexto e da redundância | `media` |
| `justificativa_criticidade` | Razão verificável da classificação de impacto | Texto | Texto preenchido | Avaliação cadastral | Cobertura visual parcial por câmera alternativa no cenário |
| `origem` | Proveniência do cadastro | Texto | `simulacao_cma` neste conjunto | Cadastro | `simulacao_cma` |

O estado operacional é observado no histórico. Uma atualização de criticidade preserva `ativo_id` e deve registrar valor anterior, novo valor, vigência, responsável e motivo. A recomendação guarda a criticidade e a justificativa usadas naquele instante para continuar auditável após mudanças no cadastro.

## Histórico

O histórico demonstrativo usa `dados/historico_simulado.csv`. Cada linha descreve uma janela de telemetria ou uma ocorrência pontual. O par `ativo_id` e `data_hora` convertido para UTC identifica uma janela de telemetria e só admite uma janela ativa por fechamento. Eventos pontuais podem compartilhar esse horário. Todos os eventos têm `evento_id` único.

| Campo | Descrição | Tipo e unidade | Obrigatoriedade e domínio | Origem | Exemplo |
| --- | --- | --- | --- | --- | --- |
| `evento_id` | Chave estável de importação e auditoria | Texto | Sempre, único | Exportador do evento | `SAT-TEL-1000` |
| `ativo_id` | Equipamento relacionado | Texto | Sempre, deve existir no cadastro | Exportador do evento | `SAT-SIM-01` |
| `data_hora` | Fim da janela ou instante de ocorrência | Data e hora com offset, RFC 3339 | Sempre, segundo inteiro, offset conhecido | Coleta ou registro da ocorrência | `2026-11-30T10:00:00-03:00` |
| `registrado_em` | Instante em que o evento ingressou no histórico de origem | Data e hora com offset, RFC 3339 | Sempre, igual ou posterior a `data_hora` | Histórico de origem | `2026-11-30T10:02:00-03:00` |
| `tipo_evento` | Identifica a carga esperada | Enum | Sempre, `telemetria`, `alarme`, `manutencao`, `inspecao` | Exportador do evento | `telemetria` |
| `origem` | Sistema ou processo que gerou o evento | Texto | Sempre, `simulacao_cma` neste conjunto | Exportador do evento | `simulacao_cma` |
| `estado_operacional` | Função observada no fim da janela ou na inspeção | Enum | Obrigatório em telemetria, presente na inspeção funcional. `operante`, `degradado`, `indisponivel`, `desconhecido`. Vazio em alarme e manutenção | Teste funcional ou inspeção | `indisponivel` |
| `indisponibilidade_min` | Duração da perda funcional observada na janela | Inteiro, min | Só em telemetria, entre 0 e 60 inclusive, vazio se incerto, presente para cálculo | Monitoramento sintético da função | `54` |
| `verificacoes_previstas` | Quantidade esperada de testes funcionais | Inteiro, verificações | Obrigatório em telemetria, igual a 10 na simulação | Agenda de monitoramento | `10` |
| `verificacoes_validas` | Testes concluídos com resultado interpretável, aprovados ou reprovados | Inteiro, verificações | Obrigatório em telemetria, entre 0 e previstas inclusive | Monitoramento sintético da função | `10` |
| `verificacoes_falhas` | Testes válidos em que a função falhou | Inteiro, verificações | Só em telemetria, entre 0 e válidas inclusive. Vazio quando não há teste válido, presente para cálculo | Monitoramento sintético da função | `9` |
| `codigo_evento` | Motivo legível por regra | Texto | Obrigatório em alarme, manutenção e inspeção, opcional em telemetria | Registro da ocorrência ou do coletor | `FALHA_FUNCIONAL_CONFIRMADA` |
| `descricao` | Evidência breve, resultado do teste ou ação registrada | Texto | Sempre | Registro da ocorrência ou do coletor | Passagem de teste no ponto de coleta sem registro local com canal de transmissão ativo |

A janela de 60 min é aberta no início e fechada no fim. Uma verificação válida pode falhar funcionalmente. Cada tipo requer uma verificação compatível com a sua função, como recepção de imagem no CFTV, legibilidade da mensagem no PMV e registro de uma passagem no SAT. Esses são procedimentos simulados de verificação, independentes de protocolos ou interfaces de um fabricante. A duração mede perda funcional ao longo da janela e as verificações são amostras. Assim, uma interrupção entre dois testes pode somar minutos de indisponibilidade mesmo quando todos os testes passam. Sem observabilidade da função, a duração fica vazia. Ocorrências de alarme e manutenção explicam a série sem entrar na fórmula como contagens.

## Qualidade, atraso e evidência independente

- A seleção de telemetria usa a janela de fechamento mais recente já registrada no instante avaliado. Compare instantes normalizados, incluindo `registrado_em <= avaliado_em`. O horário de registro serve à auditoria e ao recorte do que se sabia naquele momento.
- Uma janela tem qualidade **válida para o índice** quando a idade desde o fechamento está entre 0 e 60 min, inclusive, a cobertura é 10/10 e os campos de cálculo estão preenchidos. Com idade maior que 60 min, ela está **desatualizada**. Uma janela atual com cobertura parcial ou métricas ausentes está **incompleta**. Sem janela conhecida ou com zero verificações válidas em uma janela atual, a qualidade é **ausente**. Nesse último caso, preservar os metadados da janela recebida.
- Espaço vazio em campo numérico significa valor desconhecido, no caso de telemetria, ou não aplicável, nos eventos pontuais. O valor `0` retém seu significado quantitativo. Por exemplo, `0` falhas em `10` verificações válidas confirma que todas passaram. `0` verificações válidas com falhas em branco indica falta de observabilidade.
- Índice nulo em caso de qualidade insuficiente mantém aberta a possibilidade de diagnóstico crítico por uma inspeção funcional independente e atual. A inspeção precisa identificar o ativo, a hora, o teste e o resultado. O código `FALHA_FUNCIONAL_CONFIRMADA` exige uma inspeção registrada até a avaliação, com idade até 60 min inclusive e sem prova posterior de restabelecimento. Uma falha exclusiva do canal (`CANAL_SEM_RESPOSTA` na base) sustenta inspeção do canal e condição indeterminada se não houver outra evidência. A última observação válida permanece no histórico com seu horário.
- Dado fora do domínio ou evento com ativo inexistente segue para quarentena, com identificação do lote, arquivo, linha e motivo. Se a rejeição pertence a uma janela mais nova cujo ativo, fechamento e chegada são identificáveis no recorte, sinalizar qualidade **inconsistente** e deixar o índice atual nulo. Se o registro rejeitado conflita com uma janela já aceita no mesmo fechamento, manter a versão aceita e exibir o conflito com sua trilha. Erros sem vínculo identificável ficam no lote. Janela incompleta e bem formada entra no histórico com sua lacuna explícita.

## Consulta, atualização e processamento

| Necessidade | Organização proposta | Justificativa |
| --- | --- | --- |
| Encontrar cadastro por ID | Dicionário por `ativo_id` | A busca linear sobre `N` ativos tem custo `O(N)` no pior caso. Indexar uma vez custa tempo e memória `O(N)` e permite acesso esperado `O(1)` por ID em memória por tabela hash. |
| Consultar histórico | Dicionário com uma lista de eventos por ativo, ordenada por `data_hora` e `evento_id` | Filtrar por tipo de evento percorre apenas a lista do ativo. A busca binária encontra limites de período em `O(log M)` para uma lista ordenada de `M` eventos, seguida da leitura dos resultados. A inserção tardia numa lista ordenada pode exigir deslocar `O(M)` posições. |
| Filtrar painel | Percorrer os ativos e testar tipo, criticidade e condição do recorte avaliado | Um laço com critérios combinados é suficiente para os três ativos. Cada filtro usa o campo da fonte indicada no contrato. |
| Ordenar as recomendações | Aplicar a chave da política de priorização à lista de resultados | A ordenação estável por chave gera uma nova lista de trabalho. A política explicita o desempate final por `ativo_id`, evitando depender da ordem de chegada dos arquivos. A série histórica preserva a ordem temporal. |

Ao importar, verificar cabeçalhos, tipos e domínios antes de agrupar. Iterar sobre os eventos, resolver o ativo pela chave e anexar cada evento válido ao histórico daquele ativo. A reapresentação de um mesmo `evento_id` com conteúdo idêntico é idempotente. Conteúdo divergente sob o mesmo ID ou outra linha para a mesma janela segue para revisão, conservando a versão já aceita. Uma correção aprovada registra o vínculo com o evento substituído e o motivo, mantendo a versão original disponível para auditoria. Uma chegada fora de ordem atualiza o histórico pelo momento da ocorrência e aciona reavaliação das janelas afetadas. Ela só muda a situação corrente se alterar a seleção ou fornecer evidência vigente para a avaliação.

Depois da importação, percorrer os ativos e chamar funções separadas para selecionar a janela, avaliar qualidade, calcular o índice quando disponível, classificar a condição e aplicar a política de prioridade. O painel consome os resultados dessas funções. A separação permite conferir limites, preservar versões e comparar os mesmos registros em todas as frentes. Uma implementação persistente pode impor chaves únicas e referência ao cadastro, mantendo a gravação da observação e a atualização da projeção coerentes em caso de concorrência ou reprocessamento.

## Rastreabilidade da decisão

A recomendação proposta inclui `ativo_id`, instante da avaliação, IDs da janela e das evidências utilizadas, versão do conjunto de regras e referência à versão dos dados. Guarda as entradas com unidades, qualidade, índice ou motivo de nulidade, condição e motivo do diagnóstico, criticidade e justificativa, risco qualitativo, prioridade e ação recomendada com motivo. Um registro separado preserva decisão humana, responsável, horário e justificativa. Por exemplo, a avaliação do SAT pode referenciar `SAT-TEL-1000` para o índice e `SAT-INSP-1000` para a confirmação funcional, mantendo `SAT-ALR-1000` consultável como contexto.

## Fontes consultadas em 01/12/2026

- IETF, G. Klyne e C. Newman. A seção 5.6 fundamenta o formato de data e hora com offset. A idade de 60 min é uma escolha da equipe. [RFC 3339, Date and Time on the Internet: Timestamps](https://www.rfc-editor.org/rfc/rfc3339.html#section-5.6).
- RFC Editor, Y. Shafranovich. A seção 2 descreve cabeçalho, separação por vírgulas e escape de campos. O significado de vazios e as unidades são convenções deste contrato. [RFC 4180, Common Format and MIME Type for CSV Files](https://www.rfc-editor.org/rfc/rfc4180.html#section-2).
- Python Software Foundation. O tutorial fundamenta a lista de eventos e as chaves únicas do dicionário. A FAQ descreve o mecanismo de hash do CPython. [Data Structures](https://docs.python.org/3/tutorial/datastructures.html#dictionaries), [Design and History FAQ](https://docs.python.org/3/faq/design.html#how-are-dictionaries-implemented-in-cpython).
- Python Software Foundation. A ordenação por função de chave e a estabilidade são documentadas para `sorted()`. [Sorting Techniques](https://docs.python.org/3/howto/sorting.html).
