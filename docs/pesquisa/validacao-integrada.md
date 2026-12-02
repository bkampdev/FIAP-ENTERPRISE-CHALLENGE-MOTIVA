# Validação ponta a ponta dos cenários

Conferência documental em 01/12/2026. A base é sintética e a conferência combina leitura dos CSV, recálculo e revisão cruzada da proposta. O corte principal é 30/11/2026 às 10:05, UTC−03:00.

## Entradas e decisões conferidas

O leitor CSV estrito abriu o cadastro com **3 registros e 8 colunas** e o histórico com **10 registros e 13 colunas**. A conferência validou a unicidade dos IDs, referências ao cadastro, chaves das janelas, offsets, relação entre ocorrência e registro, contagens e domínios numéricos. Há sete janelas de telemetria, um alarme, uma inspeção e uma manutenção.

As três janelas principais têm 10 verificações válidas de 10. O recálculo usa a duração e a contagem dos CSV, sem ler os resultados esperados como entrada. Com dez testes, cada minuto inteiramente observado sem a função pesa 1 ponto, e cada teste falho pesa 4 pontos.

| Entrada e vínculo | Recálculo e regra | Prioridade e apresentação esperada |
| --- | --- | --- |
| `CFTV-SIM-01` → `CFTV-TEL-1000`, 0 min e 0 falhas | `100 − 0 − 0 = 100`, normal. Risco indeterminado, pois faltam três janelas comparáveis. | **P4, monitorar**. Comparação mostra 100 para Alfa km 12, criticidade média. |
| `PMV-SIM-01` → `PMV-TEL-1000`, 12 min e 3 falhas | `100 − 12 − 12 = 76`, atenção. Risco qualitativo elevado pela série 94, 86, 76 e inclinação de −9 pontos/h. | **P2, programar manutenção**. Comparação mostra 76, tendência em queda e criticidade alta para Beta km 28. |
| `SAT-SIM-01` → `SAT-TEL-1000`, 54 min e 9 falhas, mais `SAT-INSP-1000` | `100 − 54 − 36 = 10`, crítica. A inspeção confirma perda funcional mesmo com canal ativo. Risco de tendência indeterminado. | **P1, priorizar atendimento**. Comparação mostra 10 para Gama km 43, criticidade alta e teste de campo como evidência. `SAT-ALR-1000` fica no contexto. |
| `PMV-SIM-01` → `PMV-TEL-1100`, corte às 11:05, 0 válidas de 10 | Sem duração nem contagem de falhas. H nulo e condição indeterminada sem teste independente. | **P3, inspecionar**, com aviso ao centro de controle. A comparação atual mostra ausência, a série registra lacuna e o último H de 76 aparece datado às 10:00, com 65 min de idade. |

A ordem no corte principal é **SAT → PMV → CFTV**, pelas regras P1, P2 e P4. A inspeção estabelece o motivo do SAT apesar de haver apenas um alarme. A comparação isolada entre `CFTV-TEL-0900` e `PMV-TEL-1000`, cinco minutos após cada fechamento e tomando somente cada janela, dá H de 76 e atenção em ambas. Com risco indeterminado nos dois casos, o impacto cadastrado motiva P3 para a câmera e P2 para o painel.

Às 11:05, CFTV e SAT também ficam sem índice atual. As suas últimas janelas e a inspeção do SAT têm 65 min de idade. Os valores 100 e 10 pertencem ao corte anterior e aparecem no histórico, fora da comparação atual.

## Fronteiras e rastreabilidade

| Verificação | Resultado |
| --- | --- |
| Fronteira de condição com dados completos | 20 min e zero falhas dão H 80, normal. Com 21 min, H 79, atenção. 30 min e cinco falhas dão H 50, atenção. Com 31 min, H 49, crítica. |
| Fronteira de idade e cobertura | Uma janela conhecida com 60 min completos de idade é elegível. Com 60 min e 1 s, o índice atual fica nulo. Nove de dez verificações também tornam o índice nulo. |
| Chegada e ordem | A janela do CFTV encerrada às 10:00 e registrada às 10:02 permanece indisponível para um corte às 10:01:59. Uma janela anterior recebida depois entra no histórico pela hora de observação. |
| Índice nulo e prova independente | A regra prevê crítica com inspeção funcional severa atual, mesmo sem H ou diante de H na faixa normal. Se a única evidência é perda de comunicação, condição indeterminada. |
| Prova de retorno | No exercício de fronteira, uma inspeção confirma a perda funcional às 10:00. No corte de 10:05, uma manutenção às 10:04 com registro de troca e sem teste mantém a inspeção vigente. Uma inspeção posterior do mesmo ativo com estado `operante`, código `TESTE_FUNCIONAL_APROVADO` e descrição do teste e resultado encerra a precedência assim que é conhecida. O diagnóstico volta a usar a janela elegível ou, na ausência dela, fica indeterminado. |
| Falha de ingestão | Uma janela identificável rejeitada por domínio sinaliza inconsistência quando for a mais nova do corte. O último H segue somente como histórico. Uma duplicata divergente da mesma janela mantém a versão aceita com alerta e trilha. |
| Desempate de prioridade | Comparar primeiro a prioridade, depois a criticidade, seguida do instante de abertura mais antigo e do `ativo_id` em ordem lexical. Dois horários de abertura equivalentes com offsets distintos empatam no mesmo instante. |

Para reproduzir a recomendação, partir do `ativo_id` mostrado no painel, conferir o instante de avaliação, recuperar as entradas por `evento_id` e verificar a versão do índice, do diagnóstico e da regra de prioridade. Comparar os motivos com o cadastro usado na avaliação. O histórico registra o estado observado na origem. A recomendação registra diagnóstico, qualidade, risco, criticidade e ação. Uma decisão humana vinculada registra confirmação, ajuste ou rejeição e sua justificativa.

## Conferência da versão integrada

O [verificador dos arquivos](../../scripts/verificacao/validar_integracao.py) usa a biblioteca padrão de Python e pode ser executado a partir da raiz do repositório.

```sh
python3 scripts/verificacao/validar_integracao.py
python3 -O scripts/verificacao/validar_integracao.py
```

Ele lê cadastro e histórico, recalcula os índices, confere os recortes e compara as fronteiras em exemplos separados. As entradas alteradas de propósito produziram erro explícito para CSV com largura ou horário inválidos, cobertura 9/9, minutos fracionários, evento ainda por chegar e TXT com espaço extra. A opção `--final` exige que o README incorpore a imagem da arquitetura. Na versão anterior à consolidação do README, a ausência dessa referência aparece como pendência. A conferência de conteúdo, fontes e legibilidade permanece documental.

| Achado durante a conferência | Esperado | Obtido inicialmente | Correção conferida |
| --- | --- | --- | --- |
| Registro de reparo sem teste | A inspeção crítica permanece vigente até vencer ou surgir um teste funcional positivo. | Um evento de manutenção com código `CONFERENCIA_POS_RETORNO` encerrava a inspeção mesmo quando a descrição registrava troca sem teste. | Exigir inspeção posterior do mesmo ativo, com resultado `operante`, código `TESTE_FUNCIONAL_APROVADO` e descrição da evidência, recebida até o corte. Os casos de manutenção e teste aprovado produziram os resultados distintos esperados. |
| Destino de link com fragmento Markdown | O arquivo existe e a seção indicada é alcançável. | A conferência do caminho aceitava um destino existente mesmo com a âncora incorreta. | Verificar também o fragmento, incluindo acentos e títulos repetidos. Alterar `#referências` para `#referencias` em um caso de teste produziu falha explícita. |

A conferência das âncoras considera os títulos usados nestes documentos. [GitHub Docs, links de seção, consultado em 01/12/2026](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links).

| Evidência | Critério | Resultado observado |
| --- | --- | --- |
| Dicionário e CSV | Respeitar chaves, domínios e unidades. Preservar a distinção entre `SAT-INSP-1000` e `SAT-ALR-1000`. | Leitura estrita com 3 × 8 e 10 × 13. Duas ocorrências pontuais tinham um campo vazio omitido e deslocavam `codigo_evento`. A releitura confirmou a correção. |
| Índice, tendência e prioridade | Usar o mesmo corte, valores 100/76/10, série 94/86/76, risco qualitativo e políticas P1–P4. | As contas e a ordem no corte principal coincidiram com as propostas das frentes. |
| Diagnóstico | Respeitar a precedência da inspeção independente, idade até 60 min e a condição indeterminada do PMV. | A regra diferencia a função do equipamento da observabilidade e o dicionário prevê quarentena de janela inconsistente. |
| Arquitetura e painel | Identificar aquisição, quarentena, cálculo, diagnóstico, priorização, consulta e decisão humana. Mostrar comparação, tendência com lacuna e o mesmo eixo fictício. | A versão publicada inclui o PNG de 2002 × 1990 px conferido visualmente. O painel usa a inspeção como evidência e preserva a lacuna do PMV no corte comum de 11:05. |
| Fontes | Associar as afirmações da proposta às referências e identificar hipóteses. | O catálogo da issue #12 relaciona fontes de equipamentos e manutenção às funções observadas, e separa as hipóteses de índice, tendência e prioridade. |

Na `main` em `365f064066e2b8cdf5464890bb141dac0771d52d` após a issue #12, o verificador normal e com `-O` confirmou os resultados, 46 links relativos, incluindo 14 âncoras, e o TXT com a URL do repositório. O README dessa versão ainda não incorporava a imagem, pendência da issue #14.

Em uma cópia separada dessa mesma base com a proposta da issue #13, o README preliminar de `ca405ce379d28a164e53bf21dc1d1e9e632f6595` apresentou os nove itens, cinco RMs e as três frentes e seus aprofundamentos. A conferência com e sem `-O` confirmou 63 links relativos, incluindo 14 âncoras, e a incorporação do SVG da arquitetura. O texto explicita a qualidade **Ausente** para o PMV no corte das 11:05 e **Desatualizada** para CFTV e SAT. A publicação do README segue na issue #14. O pacote acadêmico, a etapa de envio e o Pitch são acompanhados na issue #15.
