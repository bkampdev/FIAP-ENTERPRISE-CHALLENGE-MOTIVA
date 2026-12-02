# Cenários de condição e manutenção

Os ativos, eventos, testes e locais deste exercício são sintéticos. Os três casos usam a rodovia fictícia SIM-01 e as janelas encerradas em **30/11/2026 às 10:00, UTC−03:00**, avaliadas às **10:05**. Cada janela tem 60 minutos e registra 10 de 10 verificações válidas. A avaliação usa as evidências recebidas até o corte. [Cadastro dos ativos](../../dados/ativos_simulados.csv), [histórico de eventos](../../dados/historico_simulado.csv).

## Do registro à ação

Com `U` minutos de indisponibilidade funcional, `F` testes com falha e `V` testes válidos, o índice é `H = 100 − (0,60 × 100U/60 + 0,40 × 100F/V)`. Para uma janela elegível desta base, com `V = 10`, a conta se reduz a `H = 100 − U − 4F`. Os cortes didáticos são normal para `H ≥ 80`, atenção para `50 ≤ H < 80` e crítica para `H < 50`. Uma perda funcional severa, confirmada por inspeção atual, tem precedência sobre os cortes. Consulte o [dicionário](dados.md) e os [registros](../../dados/README.md).

| Caso e localização fictícia | Observação | Conta em pontos | Diagnóstico, impacto e ação |
| --- | --- | --- | --- |
| CFTV-SIM-01, Alfa km 12 | `CFTV-TEL-1000`. Vídeo operante, 0 min indisponíveis e 0 testes falhos. | `100 − 0 − 4 × 0 = 100` | **Normal, criticidade média, P4**. A cobertura visual foi observada. Há cobertura parcial alternativa se a câmera falhar. Monitorar novas janelas. |
| PMV-SIM-01, Beta km 28 | `PMV-TEL-1000`. Painel degradado, 12 min indisponíveis e 3 testes falhos. | `100 − 12 − 4 × 3 = 76` | **Atenção, criticidade alta, P2**. A dificuldade de exibir mensagens legíveis compromete a sinalização de desvio no cenário. Programar manutenção após confirmar a função e a janela de intervenção com a operação. |
| SAT-SIM-01, Gama km 43 | `SAT-TEL-1000`. Coleta indisponível, 54 min indisponíveis e 9 testes falhos. `SAT-INSP-1000` confirmou ausência de registro local após passagem de teste com enlace ativo. | `100 − 54 − 4 × 9 = 10` | **Crítica, criticidade alta, P1**. A operação perde a coleta de tráfego do trecho sem ponto equivalente. Priorizar atendimento e confirmar a contingência com o centro de controle. |

O único alarme da base, `SAT-ALR-1000`, dá contexto ao SAT. A condição crítica vem da perda funcional observada e da inspeção. Os três testes usam a função do respectivo equipamento. A janela de 60 min, os pesos e limites apoiam a comparação didática e exigiriam validação antes de aplicação operacional.

## Tendência e lacuna

O histórico do PMV tem três janelas completas consecutivas.

| Fim da janela | Evento | U (min) | F / V | H (pontos) |
| --- | --- | ---: | ---: | ---: |
| 08:00 | `PMV-TEL-0800` | 6 | 0 / 10 | 94 |
| 09:00 | `PMV-TEL-0900` | 6 | 2 / 10 | 86 |
| 10:00 | `PMV-TEL-1000` | 12 | 3 / 10 | 76 |
| 11:00 | `PMV-TEL-1100` | Ausente | Ausente / 0 | Indisponível |

A série observada tem duas quedas, de 8 e 10 pontos. A inclinação de mínimos quadrados para 08:00, 09:00 e 10:00 é −9 pontos/h, configurando risco qualitativo elevado pela regra de tendência da Sprint 1. Às **11:05**, o evento das 11:00 registra `CANAL_SEM_RESPOSTA`. Há 10 verificações previstas e nenhuma com resultado válido. Os minutos e o total de testes falhos estão vazios. O painel mostra **sem índice**, condição **indeterminada** e tendência indisponível. A recomendação muda para **P3, inspecionar o canal e testar a função do PMV**, com aviso ao centro de controle pela criticidade alta. O último H válido, 76, permanece visível como histórico das 10:00, com 65 min de idade. Se surgir evidência funcional severa, atual e confirmada, a condição pode ser crítica ainda com este índice nulo.

## Efeito da criticidade

Compare `CFTV-TEL-0900` e `PMV-TEL-1000` cinco minutos após o fechamento de cada janela. Cada registro tem 12 min indisponíveis, três falhas em dez verificações e H de 76. Para isolar o impacto da criticidade, use somente a janela de cada ativo neste exercício, deixando o risco qualitativo indeterminado nos dois casos. Com a mesma condição de atenção, a câmera de criticidade média recebe **P3, inspecionar**, e o painel de criticidade alta recebe **P2, programar manutenção**. Esta comparação mantém os instantes originais das duas janelas.

A conferência das fronteiras e a revisão das peças integradas fazem parte da [issue #13](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/13).
