# Índice de saúde dos equipamentos

O índice de saúde `H` resume a condição funcional observada de um ativo do CMA em uma janela de 60 minutos, na escala de 0 a 100 pontos. Quanto maior, melhor a condição observada naquela janela. A duração da indisponibilidade informa quanto tempo faltou a função. A fração de verificações malsucedidas permite identificar degradação mesmo quando a função ainda está parcialmente disponível. A qualidade da medição, o diagnóstico, a criticidade e a ação são emitidos em campos próprios.

O Programa de Exploração da Rodovia da Nova 364 distingue o tempo contínuo de indisponibilidade de cada equipamento do percentual mensal de funcionamento do conjunto. Esse contrato ilustra por que a duração merece ser registrada. O recorte horário, a fórmula, os pesos, os cortes e os três exemplos do CMA são hipóteses didáticas desta Sprint, sem calibração ou vínculo com metas contratuais da Motiva. [ANTT, PER Nova 364, volume I, § 3.4.12](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/%40%40download/file#page=96)

## Entradas e cálculo

Cada registro de telemetria resume uma janela de duração fixa, encerrada em `data_hora`. Os intervalos da série são consecutivos e sem sobreposição. A janela contabiliza a união dos períodos de indisponibilidade funcional confirmada, limitada aos 60 minutos observados. Se essa duração não puder ser determinada, o campo fica ausente.

| Símbolo | Campo | Unidade e domínio | Origem e direção |
|---|---|---|---|
| U | `indisponibilidade_min` | Minutos inteiros, de 0 a 60 | Registro de indisponibilidade funcional observada. Maior valor piora H. |
| N | `verificacoes_previstas` | Contagem inteira, 10 por janela | Plano de verificação do ativo. Define a cobertura esperada. |
| V | `verificacoes_validas` | Contagem inteira, de 0 a N | Verificações com resposta funcional conclusiva, incluindo as que falharam. Define a cobertura observada. |
| F | `verificacoes_falhas` | Contagem inteira, de 0 a V | Verificações válidas cujo resultado funcional não atende ao esperado. Com V fixo, maior F piora H. |

Cada verificação precisa medir a função que o ativo presta ao CMA. Em um CFTV, o observador verifica a obtenção de imagem utilizável. Em um PMV, verifica se a mensagem de referência é exibida corretamente em teste autorizado ou ambiente simulado. Em um SAT, verifica se a passagem de referência gera o registro de tráfego esperado. Os três testes são propostas de observação, sujeitas à instrumentação disponível. Um canal que não responde produz uma verificação inconclusiva quando a função também não puder ser verificada por outra fonte. O SAT pode alimentar contagens, velocidades e classificação veicular conforme o equipamento e o contrato. [ANTT, Portaria SUROD nº 60/2026, art. 4º](https://anttlegis.antt.gov.br/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9230&cod_modulo=623&numeroAto=00000060&orgao=SUROD%2FANTT%2FMT&seqAto=ATT&tipo=POR&valorAno=2026)

```text
D = 100 × U / 60
F_pct = 100 × F / V
H = 100 − (0,60 × D + 0,40 × F_pct)
```

`D` e `F_pct` variam de 0 a 100%. Os pesos somam 1, então a penalidade tem intervalo de 0 a 100 e H fica entre 0 e 100. Um minuto confirmado reduz H em 1 ponto e um teste falho em uma janela elegível de dez reduz H em 4 pontos. A duração recebe maior peso pela persistência da perda de serviço. A taxa de falhas recebe 40% para representar problemas funcionais intermitentes. Como uma mesma interrupção pode elevar ambos os termos, eles podem ser correlacionados. O valor exato é preservado para as regras e só é arredondado na exibição.

## Elegibilidade e qualidade da janela

- Calcular H quando a janela mais recente tem duração de 60 min, campos válidos e `V = N = 10`. Para uso como índice atual, a avaliação deve ocorrer de 0 a 60 minutos após `data_hora`, inclusive, e o registro deve ter sido recebido até o instante da avaliação. Usar `registrado_em` para rastrear a chegada e `data_hora` para medir a idade.
- Quando houver janela incompleta, campo ausente, valor fora do domínio, registro futuro ou idade acima de 60 minutos, emitir `H = null` e indicar o motivo. Em `PMV-TEL-1100`, 0 de 10 verificações válidas e duração e falhas em branco indicam perda de observabilidade. Zero observado em um campo numérico permanece zero.
- Se houver uma janela mais recente identificável colocada em quarentena devido a inconsistência, exibir o motivo e manter H atual nulo. Usar a última janela válida apenas no histórico, com hora e idade. Uma janela completa que chega depois de vencer continua disponível para análise histórica.
- Campo obrigatório sem fonte aplicável a um novo tipo de ativo exige um perfil de medição próprio, com denominador e versão explícitos. A fórmula atual exige as duas entradas. Redistribuir o peso silenciosamente quebraria a comparação.

## Três cálculos reproduzíveis

Dados sintéticos da rodovia fictícia SIM-01. As janelas abaixo terminam em 30/11/2026 às 10:00 (UTC−03:00), com 10 verificações válidas de 10 previstas. A avaliação demonstrativa é às 10:05 no mesmo fuso. Os registros são `CFTV-TEL-1000`, `PMV-TEL-1000` e `SAT-TEL-1000`.

| Ativo | U (min) | F / V | D | F_pct | Cálculo em pontos | H | Leitura pelo índice |
|---|---:|---:|---:|---:|---|---:|---|
| CFTV-SIM-01 | 0 | 0 / 10 | 0% | 0% | 100 − (0,60 × 0 + 0,40 × 0) | 100 | Normal na janela |
| PMV-SIM-01 | 12 | 3 / 10 | 20% | 30% | 100 − (0,60 × 20 + 0,40 × 30) | 76 | Atenção |
| SAT-SIM-01 | 54 | 9 / 10 | 90% | 90% | 100 − (0,60 × 90 + 0,40 × 90) | 10 | Crítica |

Os cortes didáticos sobre H bruto são **normal** quando H ≥ 80, **atenção** quando 50 ≤ H < 80 e **crítica** quando H < 50. Eles sinalizam atenção a partir de uma perda superior a 20 pontos e condição crítica acima de 50 pontos de penalidade. Uma falha funcional severa, atual e confirmada por evidência independente pode determinar condição crítica inclusive sem índice. Com H nulo e sem essa evidência, a condição é indeterminada. O índice H = 100 significa que as verificações e a duração medida naquela janela não apresentaram penalidade. A comparação entre tipos serve para triagem sob a mesma janela e versão de medição, com interpretação dos testes e do impacto próprios de cada ativo.

## Conferência dos limites

Em janelas elegíveis, a fórmula se reduz a `H = 100 − U − 4 × F`. Assim, valores inteiros de U e F geram H inteiro. Os testes abaixo são casos de conferência da regra. As entradas omitidas assumem 10 verificações previstas, 10 válidas e idade de 5 min, com os demais campos consistentes.

| Caso | Entradas | Resultado |
|---|---|---|
| Corte entre normal e atenção | U = 20 ou 21 min, F = 0 | H = 80 normal ou H = 79 atenção |
| Corte entre atenção e crítica | U = 50 ou 51 min, F = 0 | H = 50 atenção ou H = 49 crítica |
| Extremo inferior | U = 60 min, F = 10 | H = 0 |
| Cobertura incompleta | U = 0 min, F = 0, V = 9 | H nulo |
| Atualidade | U = 0 min, F = 0, idade de 60 ou 61 min | H = 100 ou H nulo, respectivamente |
| Domínio inválido | U abaixo de 0, acima de 60, ou F maior que V | Entrada rejeitada, H atual nulo se for a janela mais recente identificada |

O guia da FHWA para ativos de sistemas inteligentes de transporte acompanha a disponibilidade em um intervalo de tempo e recomenda observar múltiplas medidas de desempenho. A interpretação de cada medida depende do serviço observado. Na Sprint 2, comparar pesos e cortes com inspeções e registros operacionais rotulados, acompanhando cobertura, divergências e falsos alertas. [FHWA, capítulo 5](https://ops.fhwa.dot.gov/publications/fhwahop20047/fhwahop20047.pdf#page=35)

A análise temporal da issue #8 usa a mesma escala. A política da issue #11 combina o diagnóstico com a evolução histórica e a criticidade.

## Referências

- Agência Nacional de Transportes Terrestres. *Programa de Exploração da Rodovia, Nova 364, volume I*, § 3.4.12. Distingue indisponibilidade individual e desempenho mensal do conjunto no contexto daquela concessão. Consulta em 01/12/2026. [Anexo do contrato](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/%40%40download/file#page=96)
- ANTT, Superintendência de Infraestrutura Rodoviária. Portaria SUROD nº 60, de 26/08/2026. O art. 4º contextualiza o SAT e o sensoriamento de tráfego nas concessões. Consulta em 01/12/2026. [Texto da portaria](https://anttlegis.antt.gov.br/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9230&cod_modulo=623&numeroAto=00000060&orgao=SUROD%2FANTT%2FMT&seqAto=ATT&tipo=POR&valorAno=2026)
- Federal Highway Administration. *Applying Transportation Asset Management to Intelligent Transportation Systems Assets: A Primer* (FHWA-HOP-20-047, 2022), capítulo 5, p. 23. Contextualiza o uso de disponibilidade e de múltiplas medidas de desempenho de ativos. Consulta em 01/12/2026. [Relatório técnico](https://ops.fhwa.dot.gov/publications/fhwahop20047/fhwahop20047.pdf#page=35)
