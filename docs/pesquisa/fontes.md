# Fontes e revisão técnica das três frentes

Issue #12 · Fontes públicas consultadas em **01/12/2026**. Revisão das entregas #2–#11 integradas até `6e584179cf49520de1c80161b19fff4a6e3c6db5`.

A revisão relaciona cada fonte ao trecho que sustenta a afirmação. Os documentos contratuais explicam funções e responsabilidades em concessões específicas. Os manuais técnicos descrevem testes e modos de falha. Os cenários SIM-01, pesos, limiares e recomendações P1–P4 são hipóteses do CMA. A base da Sprint 1 é sintética.

## Frente 1 — Equipamentos e manutenção

### F1. Motiva AutoBAn

*Carta de Serviços ao Usuário*, janeiro de 2026, §§ 3.6–3.7, p. 6. A operadora descreve o PMV como canal de informação e o uso das câmeras pelo CCO para monitorar tráfego e apoiar o atendimento. O documento fundamenta as funções de CFTV e PMV no contexto de uma operação da Motiva. [Carta de Serviços](https://rodovias.motiva.com.br/content/dam/conteudo-multicanal/rodovias/conteudo/pt/midia/autoban/carta-aos-usuarios/CARTA%20DE%20SERVI%C3%87OS%20AO%20USU%C3%81RIO%20-%20Atualizada_jan_2026.pdf#page=6).

### F2. ANTT PER

Agência Nacional de Transportes Terrestres. *Programa de Exploração da Rodovia, Nova 364, volume I*, anexo do contrato da concessão de 2025. O § 3.4.2.2 detalha contagem, velocidade e classificação de tráfego, o § 3.4.2.4 define o monitoramento visual por CFTV e o § 3.4.2.5 especifica a função de avisos do PMV fixo e a interface com o CCO. O § 3.4.12 distingue duração da indisponibilidade individual e desempenho mensal do conjunto de equipamentos. O contrato é referência de função e métrica naquele contexto. [PER da Nova 364](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/nova-364/documentos-de-gestao/contrato-e-anexos/anexos-do-contrato/per-vl-1.pdf/@@download/file#page=63).

### F3. FHWA ITS

- Vick, C. e Sumner, R., PB Farradyne para a Federal Highway Administration (FHWA). *Guidelines for Transportation Management Systems Maintenance Concept and Plans*, FHWA-OP-04-011, dezembro de 2002, cap. 2 e apêndice B. O apêndice orienta verificar vídeo local e no centro, foco e PTZ quando disponível, cabos e alimentação, e executar testes de linhas, colunas e caracteres do painel. Os procedimentos são exemplos, com parte da instrumentação de vídeo própria da época. [Guia em PDF](https://tmcpfs.ops.fhwa.dot.gov/cfprojects/uploaded_files/Guidelines%20for%20TMS%20Maintenance.pdf) · [Apêndice B em HTML](https://ops.fhwa.dot.gov/docs/TMSMaintCptandPlans/appendix-b.htm).
- Federal Highway Administration. *Applying Transportation Asset Management to Intelligent Transportation Systems Assets: A Primer*, FHWA-HOP-20-047, janeiro de 2022, caps. 5 e 6. O cap. 5 contextualiza disponibilidade em um intervalo e o uso de múltiplas medidas de desempenho. O cap. 6 distingue consequências de falhas e modalidades de manutenção por evento, intervalo e condição. A aplicação ao caso SIM-01 é inferência da equipe. [Capítulo 5, p. 23](https://ops.fhwa.dot.gov/publications/fhwahop20047/fhwahop20047.pdf#page=35) · [Capítulo 6](https://ops.fhwa.dot.gov/publications/fhwahop20047/chap6.htm).

### F4. FHWA detectores

Klein, L. A., Mills, M. K. e Gibson, D. R. P., Federal Highway Administration. *Traffic Detector Handbook*, 3ª ed., vol. II, FHWA-HRT-06-139, outubro de 2006, cap. 6. As seções de falhas e testes de laços indutivos descrevem ausência de chamada, chamada contínua, intermitência, continuidade, isolamento e teste de passagem. O caso do CMA aplica esses mecanismos ao laço do SAT fictício. Impactos de temporização semafórica do manual pertencem ao contexto de interseções. [Capítulo 6](https://www.fhwa.dot.gov/publications/research/operations/its/06139/chapt6.cfm).

### F5. DOE FEMP

Sullivan, G. P., Pugh, R., Melendez, A. P. e Hunt, W. D., Pacific Northwest National Laboratory para o U.S. Department of Energy, Federal Energy Management Program. *Operations & Maintenance Best Practices: A Guide to Achieving Operational Efficiency*, Release 3.0, agosto de 2010, §§ 5.2–5.4. Sustenta a diferença entre ação depois da falha, rotina preventiva programada e ação orientada por medições de condição. Resultados econômicos do guia se referem aos seus próprios contextos. [Guia do DOE/FEMP](https://www.energy.gov/sites/default/files/2020/04/f74/omguide_complete_w-eo-disclaimer.pdf#page=49).

## Frente 2 — Dados, indicadores e critérios de qualidade

### F6. RFC de tempo e CSV

- Klyne, G. e Newman, C., IETF. *Date and Time on the Internet: Timestamps*, RFC 3339, julho de 2002, § 5.6. Sustenta horários de calendário com offset explícito e permite normalizar instantes. A janela e a idade máxima são parâmetros do CMA. [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339.html#section-5.6).
- Shafranovich, Y., RFC Editor. *Common Format and MIME Type for Comma-Separated Values (CSV) Files*, RFC 4180, outubro de 2005, § 2. Descreve o formato usual com vírgula, cabeçalho opcional e aspas para campos que exigem escape. A escolha de cabeçalho obrigatório, unidade e o significado dos vazios vêm do contrato do CMA. [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180.html#section-2).

### F7. Python Software Foundation

*Data Structures*, *Design and History FAQ*, *Sorting Techniques* e documentação de `bisect`, `csv` e `unittest`, Python 3. As seções examinadas fundamentam listas, chaves únicas e consulta por hash no CPython, ordenação estável por chave, busca de limite em lista ordenada, leitura tabular por cabeçalho e testes automatizados com cenários isolados. O custo constante de busca por chave é esperado sob distribuição adequada de hash. [Estruturas](https://docs.python.org/3/tutorial/datastructures.html#dictionaries) · [FAQ de implementação](https://docs.python.org/3/faq/design.html#how-are-dictionaries-implemented-in-cpython) · [Ordenação](https://docs.python.org/3/howto/sorting.html) · [`bisect`](https://docs.python.org/3/library/bisect.html) · [`csv`](https://docs.python.org/3/library/csv.html) · [`unittest`](https://docs.python.org/3/library/unittest.html).

### F8. ANTT monitoramento de tráfego

Superintendência de Infraestrutura Rodoviária da ANTT. *Portaria SUROD nº 60*, 26/08/2026, publicada internamente em 02/09/2026. O art. 4º, § 1º, inciso I, inclui o SAT no monitoramento para contagens, velocidade, classificação veicular e demais dados nos casos previstos no PER ou no contrato. O art. 6º orienta avaliar consistência, integridade e fidedignidade dos dados. A URL abaixo abre o texto dos arts. 1º a 15. [Portaria SUROD nº 60](https://anttlegis.antt.gov.br/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9230&cod_modulo=623&numeroAto=00000060&orgao=SUROD%2FANTT%2FMT&seqAto=ATT&tipo=POR&valorAno=2026).

## Frente 3 — Tendência, prioridade, arquitetura e painel

### F9. NIST e SEMATECH

*e-Handbook of Statistical Methods*, §§ 4.1.4.1, 4.4.3.1 e 4.4.4.1. A minimização da soma dos quadrados dos resíduos fundamenta a inclinação e o intercepto da reta. O manual discute sensibilidade a observações atípicas, limites de extrapolação e uso de gráficos de resíduos para verificar o ajuste com séries mais longas. O limite de −5 pontos de saúde por hora e a quantidade mínima de janelas são hipóteses demonstrativas. [Regressão linear](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm) · [Mínimos quadrados](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd431.htm) · [Avaliação do ajuste](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd441.htm).

### F10. FHWA risco

Federal Highway Administration, Office of Asset Management. *Risk-Based Transportation Asset Management: Evaluating Threats, Capitalizing on Opportunities*, relatório 1, FHWA-HIF-12-035, junho de 2012, fig. 1 e discussão de análise e tratamento. O relatório fundamenta considerar ocorrência e consequência em conjunto e preservar o motivo da decisão. O CMA usa indício qualitativo de degradação, criticidade contextual e uma política didática de triagem. [Relatório da FHWA](https://www.fhwa.dot.gov/asset/pubs/hif12035.pdf#page=14).

### F11. W3C e NIST IA

- World Wide Web Consortium. *Web Content Accessibility Guidelines* (WCAG) 2.2, recomendação de dezembro de 2024, critério 1.4.1. Sustenta exibir condição, qualidade e prioridade com rótulos ou outros sinais além da cor. [Uso de cor](https://www.w3.org/TR/WCAG22/#use-of-color).
- National Institute of Standards and Technology. *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1, janeiro de 2023, §§ 3 e 5, especialmente características de confiabilidade, transparência e MAP 3.5 sobre supervisão humana. Fundamenta manter responsáveis, limitações e avaliação das saídas de um apoio futuro por IA. [AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf).

### F12. SQLite e Streamlit

- SQLite. *SQLite Foreign Key Support*, § 2, *Frequently Asked Questions*, item 5, e *Query Planning*, § 3.1. A aplicação deve habilitar chaves estrangeiras por conexão. O limite de um escritor simultâneo é relevante ao justificar um protótipo local e reavaliar a escolha para cargas concorrentes. Um índice adequado pode atender à filtragem e à ordenação na mesma consulta de histórico. [Chaves estrangeiras](https://www.sqlite.org/foreignkeys.html#fk_enable) · [Concorrência](https://www.sqlite.org/faq.html#q5) · [Planejamento de consulta](https://sqlite.org/queryplanner.html).
- Streamlit. *Chart elements*. A documentação confirma recursos de gráficos de linha, barras e dispersão para tendência, comparação e esquema por quilômetro fictício. Esses recursos fundamentam uma escolha para a Sprint 2. [Componentes de gráficos](https://docs.streamlit.io/develop/api-reference/charts).

### F13. AASHTO, ITE e NEMA

- *Object Definitions for Dynamic Message Signs*, NTCIP 1203 v03.05, setembro de 2014, § 3.5.3.1.3.3. Fundamenta a consulta de erros por pixel quando o painel oferece o recurso compatível de teste. O painel precisa de verificação da mensagem e da legibilidade. [NTCIP 1203](https://www.ntcip.org/file/2018/11/NTCIP1203v03f.pdf).
- *Object Definitions for Closed Circuit Television (CCTV) Camera Control*, NTCIP 1205 v01Amd1, setembro de 2014, §§ 1.1 e 2.4. Fundamenta objetos de controle como posição, foco e zoom. Medições internas e utilidade do vídeo dependem da instrumentação e do equipamento instalado. [NTCIP 1205](https://www.ntcip.org/file/2018/11/NTCIP1205v01Amd1-14j-1.pdf).
- *Environmental Sensor Station (ESS) Interface Protocol*, NTCIP 1204 v04.26b, abril de 2022, §§ 5.8.1 e 5.11.3.9. Os códigos `101` em objeto de umidade relativa e `1001` em objeto de temperatura do pavimento são específicos de seus campos e unidades. A estação meteorológica está fora do recorte demonstrativo. Uma contagem de 101 veículos pode ser uma medida válida do SAT. [NTCIP 1204](https://www.ntcip.org/file/2022/04/NTCIP-1204v0426b-2021_AsPublished.pdf).

### F14. Draw.io

Draw.io. *Supported export formats*. Documenta a exportação em SVG e PNG a partir da mesma fonte editável. A fonte `.drawio` e as duas imagens permitem conferir e atualizar o fluxo proposto. [Formatos de exportação](https://www.drawio.com/docs/manual/export/export-diagram/).

## Registro da revisão cruzada

| Frente e material examinado | Observação e tratamento |
| --- | --- |
| **1 · Equipamentos e manutenção (#2–#3)** | As seções do PER e a carta da Motiva sustentam as funções. O apêndice B da FHWA descreve testes de câmera e painel e o *Traffic Detector Handbook* documenta mecanismos de falha do laço. A distinção entre estratégias de manutenção segue o DOE/FEMP, §§ 5.2–5.4. Os impactos no trecho são consequências possíveis e dependem de redundância e contexto. [Equipamentos](equipamentos.md) · [Manutenção](manutencao.md). |
| **2 · Dados, índice, cenários e diagnóstico (#4–#7)** | A janela de 60 min, a cobertura 10/10, os limites 80 e 50 e a referência linear fictícia coincidem entre cadastro, CSVs, índice e diagnóstico. Recalculados 100, 76 e 10 pontos no corte de 10:05. `SAT-INSP-1000` confirma a falha funcional do SAT. `PMV-TEL-1100` indica perda de observabilidade. O PER § 3.4.12 e a FHWA contextualizam disponibilidade. Os pesos, cortes e ações são hipóteses da equipe. As duas referências à Portaria SUROD no índice foram atualizadas para o endereço com o texto do ato, após conferência do art. 4º, § 1º, inciso I. [Dados](dados.md) · [Cenários](cenarios.md) · [Índice](indice-saude.md) · [Diagnóstico](diagnostico.md). |
| **3 · Tendência e prioridade (#8 e #11)** | Recalculada a série 94, 86 e 76, com duas quedas, inclinação de −9 pontos/h, intercepto de 283/3 pontos e projeção ilustrativa de 202/3 pontos. A tendência usa janelas consecutivas comparáveis e mantém as lacunas. A ordem documentada às 10:05 é SAT P1, PMV P2 e CFTV P4. Às 11:05, o PMV fica com H nulo, condição indeterminada e P3 com aviso ao CCO. O caso hipotético com H de 82 mantém o H da janela e vai a P1 se houver confirmação independente e atual de falha severa. [Tendências](tendencias.md) · [Priorização](priorizacao.md). |
| **3 · Arquitetura e painel (#9–#10)** | Conferidos o texto do fluxo, a fonte editável, o SVG e o PNG de 2002 × 1990 px. As representações preservam as mesmas etapas de importação, quarentena, histórico, qualidade, evidência funcional e decisão humana. O painel exibe `SAT-INSP-1000` como evidência e `SAT-ALR-1000` como contexto. Distingue o índice atual do histórico datado e indica insuficiência de dados quando cabível. WCAG 2.2 fundamenta rótulos além da cor e NIST AI RMF fundamenta transparência e supervisão na proposta de apoio futuro. [Arquitetura](../diagramas/README.md) · [Painel e IA](painel-ia.md). |

O exemplo da priorização chama `PMV-TEL-1100` de “janela incompleta”. O dicionário e o painel definem **Ausente** como rótulo de qualidade para uma janela atual com zero verificações válidas. A janela recebida permanece identificada. O índice nulo, a condição **Indeterminada** e a ação **P3** permanecem coerentes nas três frentes.

O README central será conferido na integração da issue #14, incluindo o uso do rótulo **Ausente** nesse exemplo, os caminhos das fontes e a imagem da arquitetura.
