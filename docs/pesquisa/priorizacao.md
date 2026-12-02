# Priorização de manutenção no CMA

O CMA propõe uma ordem de triagem a partir do diagnóstico atual, de um indício qualitativo de degradação e do impacto operacional da perda de função. A operação confirma o contexto e autoriza a resposta. A política é didática e será avaliada na Sprint 2 com evidências operacionais.

## Entradas da decisão

| Entrada | Como é determinada | Uso |
|---|---|---|
| Condição atual | Diagnóstico de normal, atenção, crítica ou indeterminada, com base no [índice](indice-saude.md) e nas evidências de funcionamento | Representa o estado atual que orienta a primeira decisão da tabela |
| Qualidade dos dados | Cobertura, validade, idade da última janela e origem da confirmação funcional | Explica lacunas na avaliação. Condição indeterminada leva à inspeção, com aviso ao centro de controle em ativos de criticidade alta |
| Risco qualitativo de degradação | **Elevado** se a [tendência](tendencias.md) elegível registra duas quedas sucessivas e inclinação ≤ −5 pontos/h. **Sem indício na série** quando há série elegível e o critério não é satisfeito. **Indeterminado** se faltam janelas comparáveis. | Permite antecipar a triagem com base na evolução recente. O risco é um indício sem probabilidade calibrada |
| Criticidade operacional | Classe baixa, média ou alta do cadastro, determinada pelo impacto e pela alternativa de atendimento | Dimensiona a consequência da perda de função e desempata prioridades |

O diagnóstico classifica como crítica uma falha funcional severa, atual e confirmada, ainda que H seja nulo. Para essa precedência, usar evidência da falha funcional independente do sinal de conectividade. A evidência deve estar vinculada ao ativo e ao evento, ter sido observada nos últimos 60 minutos e estar disponível na hora da avaliação. Uma comprovação posterior de restabelecimento encerra a precedência. Perda de comunicação isolada, sem condição funcional verificável por outra fonte, leva a diagnóstico indeterminado. Se houver H elegível e nenhuma falha severa confirmada, valem os cortes sobre H bruto. A prioridade recebe esse diagnóstico uma vez. H, alarme e estado que sustentam a mesma observação ficam na trilha de evidências. O componente de tendência acrescenta variação histórica, sem somar novamente o valor de H nem a contagem de alarmes.

## Escala de criticidade

- **Alta** quando a perda elimina uma função relevante de segurança ou continuidade no trecho, sem alternativa equivalente imediata. No trecho Beta, o PMV é o meio local de aviso ao condutor. No trecho Gama, o SAT é a única fonte de detecção para o acompanhamento daquele segmento.
- **Média** quando a função é relevante, mas há uma alternativa parcial que reduz o impacto. No trecho Alfa, a cobertura adjacente do CFTV permite ver parte do segmento enquanto a câmera principal é recuperada.
- **Baixa** quando existe alternativa equivalente e a perda isolada tem impacto localizado. Uma câmera auxiliar com cobertura equivalente ativa teria criticidade baixa. O exemplo ilustra a classe sem incluir um quarto ativo no conjunto sintético.

A criticidade deve ser justificada no cadastro e revisada pela operação quando disponibilidade de alternativas, serviços atendidos ou contexto do trecho mudar. A distinção entre indícios de ocorrência e consequência se inspira na gestão de risco de ativos de transporte. Para o CMA, as classes acima são uma proposta local. [FHWA, Risk-Based Transportation Asset Management](https://www.fhwa.dot.gov/asset/pubs/hif12035.pdf#page=14)

## Tabela de decisão

Aplicar a primeira regra correspondente, na ordem abaixo. As prioridades começam em P1, a mais urgente. A política recomenda triagem, independentemente do plano de atendimento que venha a ser adotado na operação.

| Regra | Condição | Criticidade e risco | Prioridade e ação |
|---|---|---|---|
| R1 | Crítica | Qualquer | **P1 · Priorizar atendimento**. Confirmar impacto com o centro de controle e encaminhar conforme procedimento operacional. |
| R2 | Atenção | Criticidade alta **ou** risco elevado | **P2 · Programar manutenção**. Confirmar a intervenção e combinar janela com a operação. |
| R3 | Indeterminada | Qualquer | **P3 · Inspecionar**. Verificar a coleta e a função com evidência independente. Em criticidade alta, avisar o centro de controle para checagem e eventual contingência. |
| R4 | Atenção ou normal | Qualquer risco na atenção que chegou a esta regra. Risco elevado na condição normal. | **P3 · Inspecionar**. Confirmar o indício com teste direcionado e buscar a causa. |
| R5 | Normal | Sem indício na série ou risco indeterminado | **P4 · Monitorar**. Acompanhar novas janelas e explicitar o status de tendência. |

Para ordenar recomendações no mesmo instante de avaliação, usar prioridade crescente, criticidade decrescente (alta, média, baixa), instante mais antigo de abertura da pendência e, por fim, `ativo_id` em ordem lexical. A abertura é o início registrado da pendência ainda ativa. Quando não houver pendência anterior, usar o instante que gerou a recomendação atual. Num exercício de desempate, dois casos P3 de criticidade média, abertos às 08:00 e às 09:00 no mesmo fuso, entram nessa ordem. Se prioridades, criticidades e horários coincidirem, `CFTV-SIM-01` precede `PMV-SIM-01` pela chave estável. Esses são casos ilustrativos de ordenação, separados dos eventos dos CSVs. A decisão humana pode alterar a ordem diante de evidência operacional nova, registrando o motivo.

## Aplicação nos três ativos simulados

Rodovia fictícia SIM-01. Avaliação em 30/11/2026 às 10:05 (UTC−03:00), com janelas válidas encerradas às 10:00.

| Ativo e referência fictícia | H e qualidade | Condição | Risco qualitativo | Criticidade | Resultado e justificativa |
|---|---|---|---|---|---|
| CFTV-SIM-01 · Alfa km 12 | 100, 10/10 | Normal | Indeterminado, sem série elegível | Média | R5 · P4 monitorar. A janela observada está na faixa normal. |
| PMV-SIM-01 · Beta km 28 | 76, 10/10 | Atenção | Elevado, H 94 → 86 → 76 e b = −9 pontos/h | Alta | R2 · P2 programar manutenção. O impacto justifica P2 mesmo sem o indício. A queda orienta a inspeção antes da intervenção. |
| SAT-SIM-01 · Gama km 43 | 10, 10/10 | Crítica | Indeterminado, sem série elegível | Alta | R1 · P1 priorizar atendimento. O H está na faixa crítica e a inspeção `SAT-INSP-1000` confirma perda da função. O alarme `SAT-ALR-1000` fica como contexto. |

Ordem obtida **SAT-SIM-01 → PMV-SIM-01 → CFTV-SIM-01**. Para isolar o efeito da criticidade, compare a janela histórica do CFTV encerrada às 09:00 (12 min indisponíveis, 3 falhas de 10 testes, H = 76) com a janela do PMV às 10:00 (H = 76). Avalie cada janela cinco minutos após o encerramento, em um exercício controlado que mantém o risco indeterminado nos dois casos ao usar somente essas janelas. O CFTV com criticidade média fica em P3. O PMV com criticidade alta fica em P2. Cada registro é comparado na mesma idade e a condição é a mesma. Esse exercício preserva a avaliação anterior, em que a série do PMV é elegível.

No evento `PMV-TEL-1100`, a avaliação às 11:05 encontra a janela incompleta do PMV com 0/10 verificações válidas e produz H nulo. Sem confirmação independente de falha severa, a condição e o risco ficam indeterminados. A saída passa a R3 · P3 inspecionar, com aviso ao centro de controle pela criticidade alta. O H histórico de 76 continua visível com sua hora. Se evidência funcional independente atual confirmar falha severa, R1 prevalece.

Em um teste hipotético separado dos CSVs, uma janela de 60 min com 10 min de indisponibilidade e 2 testes falhos em 10 válidos produz H = 100 − 10 − 4 × 2 = 82. Se uma inspeção independente e atual confirma falha severa, a condição é crítica e a ação é R1 · P1. A recomendação guarda o H da janela e a evidência da falha atual para que se possa reproduzir a precedência.

## Registro da recomendação

Registrar `ativo_id`, instante de avaliação, IDs dos eventos de origem, janela e cobertura, índice bruto ou motivo de indisponibilidade, diagnóstico, evidência funcional quando aplicável, risco e razões do seu estado, criticidade e a justificativa de cadastro. Guardar a versão das regras, a primeira regra que se aplicou, a ação recomendada e o motivo. Quando a operação confirmar ou alterar a ação, registrar decisão humana, responsável, horário e justificativa. A recomendação documental não constitui ordem de serviço, ganho de disponibilidade nem redução medida de incidentes. A Sprint 2 deverá confrontar a política com avaliações humanas e verificar falsos alertas, conflitos de evidência e efeitos sobre a fila.

## Referência

- Federal Highway Administration. *Risk-Based Transportation Asset Management: Evaluating Threats, Capitalizing on Opportunities* (FHWA-HIF-12-035, 2012), figura 1. O exemplo de registro de riscos fundamenta a distinção entre evidência de ocorrência, consequência e tratamento. Consulta em 01/12/2026. [Relatório técnico](https://www.fhwa.dot.gov/asset/pubs/hif12035.pdf#page=14)
