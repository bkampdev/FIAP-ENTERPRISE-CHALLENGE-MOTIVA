# Equipamentos rodoviários, falhas e efeitos operacionais

Frente 1, aprofundamento A · Issue #2

O CMA acompanha três funções distintas: observar a rodovia com CFTV, informar quem trafega com um PMV fixo e medir o tráfego com um SAT. A Carta de Serviços da Motiva AutoBAn descreve o uso das câmeras pelo Centro de Controle Operacional (CCO) e a comunicação com os usuários por PMV. O PER da Nova 364 fornece um exemplo contratual público para os três tipos. [Motiva AutoBAn, §§3.6–3.7](#f1-motiva-autoban) · [ANTT, §§3.4.2.2, 3.4.2.4 e 3.4.2.5](#f2-antt-per).

| Tipo e função | Modos de falha ou degradação | Sinais observáveis e como confirmar | Efeito operacional possível |
| --- | --- | --- | --- |
| **CFTV** — imagem para acompanhar a via, verificar ocorrências e orientar a resposta do CCO. | Imagem turva por sujeira ou foco, vídeo congelado ou ausente, perda de comando de movimento/zoom em câmera que oferece essa função. Energia, cabo, conector e enlace são hipóteses de causa. | Idade do último quadro útil, interrupções, nitidez e resultado de teste da imagem. Comparar vídeo local com o recebido no CCO. Em modelo com PTZ, testar pan, tilt e zoom quando aplicáveis. Uma cena parada pode ser genuinamente estática. | Menor cobertura visual ou atraso para reconhecer um incidente. A consequência depende da sobreposição de outra câmera ou da possibilidade de confirmação em campo. [ANTT, §3.4.2.4](#f2-antt-per) · [FHWA, Camera System](#f3-fhwa-its). |
| **PMV fixo** — exibe avisos de incidentes e orientações do CCO antes de pontos em que o motorista ainda pode mudar sua rota. | Segmento de LEDs apagado, luminosidade inadequada, painel apagado ou mensagem desatualizada/incorreta. Falta de resposta remota também pode estar no enlace. | Conferir caracteres, linhas/colunas e legibilidade. Comparar a mensagem válida para aquele trecho com a exibição efetivamente observada. O recebimento de um comando ou a conexão de rede só comprova a etapa de comunicação. | Informação incompleta reduz a capacidade de aviso. Uma orientação errada em uma bifurcação pode levar o usuário a uma pista bloqueada, mesmo com o painel ligado. [ANTT, §3.4.2.5](#f2-antt-per) · [FHWA, Dynamic Message Signs](#f3-fhwa-its). |
| **SAT** — mede por faixa contagem, velocidade e classificação dos veículos onde a tecnologia instalada oferece essas medidas. O caso simulado usa um detector por laço indutivo. | Detecção intermitente, ausência de pulsos ou detecção contínua. No laço, ruptura de fio, perda de isolamento e defeito na unidade eletrônica são hipóteses. A coleta local também pode funcionar quando a transmissão falha. | Contagem por faixa e intervalo, presença fixa e discrepância em relação a observação independente. Confirmar com uma passagem de teste observada, sem leitura no coletor, ou inspeção técnica. Um intervalo com zero veículos pode representar tráfego realmente vazio. | Subcontagem, supercontagem ou lacunas distorcem as séries de volume e podem prejudicar a avaliação da fluidez e o planejamento de capacidade. [ANTT, §3.4.2.2](#f2-antt-per) · [FHWA, cap. 6](#f4-fhwa-detectores). |

As funções e os testes acima fundamentam a proposta de monitoramento. O CMA guardaria o horário, o teste, a saída esperada, a saída observada e a origem da evidência. Para CFTV, PMV e SAT, o teste funcional mede respectivamente imagem útil, mensagem legível e correta, e detecção de passagem conhecida. A disponibilidade do canal de coleta é registrada à parte. As grandezas detalhadas por tipo são candidatas a instrumentação na Sprint 2. A base da Sprint 1 usa o resultado agregado das verificações e os registros descritivos.

Em PMVs que oferecem o recurso `PixelTest`, NTCIP 1203 permite consultar falhas por pixel. É uma evidência complementar à conferência do texto exibido e de sua legibilidade. Para CFTV, NTCIP 1205 descreve objetos de controle de câmera, lente e PTZ. A avaliação da utilidade do vídeo e a disponibilidade de métricas internas exigem observações e documentação do equipamento instalado. [AASHTO/ITE/NEMA, NTCIP 1203 e 1205](#f5-ntcip).

Uma verificação local ajuda a separar quatro situações. Saída correta no local e ausente no CCO orienta a triagem do enlace. Falta de alimentação medida no ponto orienta a investigação da infraestrutura de energia. Saída degradada com alimentação e canal disponíveis orienta a inspeção do equipamento ou da configuração. Neblina, luminosidade do entorno e variações reais de volume são fatores externos a verificar antes de atribuir uma anomalia a defeito interno. Uma hipótese de causa permanece como tal até a confirmação técnica. [FHWA, apêndice B](#f3-fhwa-its) · [FHWA, testes de laços](#f4-fhwa-detectores).

## Criticidade no trecho

A criticidade descreve a consequência potencial de perder a função, considerando o serviço prestado e a alternativa disponível no trecho. Alta representa consequência relevante para segurança ou continuidade com alternativa insuficiente. Média representa impacto operacional com cobertura parcial ou alternativa viável. Baixa representa impacto contido com substituição adequada. A mesma tecnologia pode receber níveis diferentes em locais distintos. Essa escala é proposta do CMA. [FHWA, Applying TAM to ITS Primer, cap. 6](#f3-fhwa-its).

| Ativo sintético | Referência linear fictícia | Criticidade | Justificativa do cenário |
| --- | --- | --- | --- |
| `CFTV-SIM-01` | SIM-01, Alfa, km 12 | Média | Outra câmera cobre parte do trecho. |
| `PMV-SIM-01` | SIM-01, Beta, km 28 | Alta | Aviso de desvio antes de bifurcação sem painel alternativo. |
| `SAT-SIM-01` | SIM-01, Gama, km 43 | Alta | Único ponto de coleta no trecho fictício. |

Uma mensagem errada observada em um PMV pode ter consequência imediata mesmo com um único evento. Alarmes repetidos de reconexão podem justificar investigar a observabilidade. A ausência de alarmes também merece atenção quando o coletor perdeu contato com o ativo. A confirmação da função e o impacto do trecho conduzem a decisão. [Issue de diagnóstico](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/7).

## Fontes consultadas em 01/12/2026

### F1. Motiva AutoBAn

Motiva AutoBAn. *Carta de Serviços ao Usuário*, janeiro de 2026, §§ 3.6–3.7, p. 6. Descreve a função dos painéis e o uso de câmeras pelo centro de controle da concessionária. [Carta de Serviços](https://rodovias.motiva.com.br/content/dam/conteudo-multicanal/rodovias/conteudo/pt/midia/autoban/carta-aos-usuarios/CARTA%20DE%20SERVI%C3%87OS%20AO%20USU%C3%81RIO%20-%20Atualizada_jan_2026.pdf#page=6).

### F2. ANTT PER

Agência Nacional de Transportes Terrestres. *Programa de Exploração da Rodovia, Nova 364, volume I*, anexo de concessão de 2025, §§ 3.4.2.2, 3.4.2.4 e 3.4.2.5. Documenta funções de SAT, CFTV e PMV fixo. [PER, pp. 63–66](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/@@download/file#page=63).

### F3. FHWA ITS

- Vick, C. e Sumner, R., PB Farradyne para a Federal Highway Administration (FHWA). *Guidelines for Transportation Management Systems Maintenance Concept and Plans*, FHWA-OP-04-011, dezembro de 2002, apêndice B. Apoia os sinais e testes de imagem, conectores, alimentação e exibição de caracteres. [Apêndice B](https://ops.fhwa.dot.gov/docs/TMSMaintCptandPlans/appendix-b.htm).
- Federal Highway Administration. *Applying Transportation Asset Management to Intelligent Transportation Systems Assets: A Primer*, FHWA-HOP-20-047, janeiro de 2022, cap. 6. Discute as diferentes consequências de falhas de dispositivos ITS. [Capítulo 6](https://ops.fhwa.dot.gov/publications/fhwahop20047/chap6.htm).

### F4. FHWA detectores

Klein, L. A., Mills, M. K. e Gibson, D. R. P., Federal Highway Administration. *Traffic Detector Handbook*, 3ª ed., vol. II, FHWA-HRT-06-139, outubro de 2006, cap. 6. Descreve sintomas, mecanismos e verificações de laços indutivos. [Capítulo 6](https://www.fhwa.dot.gov/publications/research/operations/its/06139/chapt6.cfm).

### F5. NTCIP

- AASHTO, ITE e NEMA. *Object Definitions for Dynamic Message Signs*, NTCIP 1203 v03.05, setembro de 2014, § 3.5.3.1.3.3. Define leitura de status de pixel em equipamento com recurso de teste compatível. [Norma de PMV](https://www.ntcip.org/file/2018/11/NTCIP1203v03f.pdf).
- AASHTO, ITE e NEMA. *Object Definitions for Closed Circuit Television (CCTV) Camera Control*, NTCIP 1205 v01Amd1, setembro de 2014, §§ 1.1 e 2.4. Delimita objetos de controle de câmera como posicionamento, foco e zoom. [Norma de CFTV](https://www.ntcip.org/file/2018/11/NTCIP1205v01Amd1-14j-1.pdf).
