# Plano da Sprint 2

Construir um protótipo local que processe o conjunto sintético, explique recomendações e permita conferir o caminho de cada evidência do arquivo ao painel. O fluxo deve ser repetível com os mesmos dados, instante de avaliação e versões de regras. [Escopo](escopo.md) · [Arquitetura](diagramas/README.md)

## Funcionalidades e sequência

| Ordem | Entrega e dependências | Critério de aceite |
| --- | --- | --- |
| 1 | **Contrato e importação.** Partir de #4/#6. Ler cadastro e histórico por lote, validar IDs, unidades e instantes e registrar erros por linha. | Os três ativos são importados com os vínculos corretos. Zero observado e campo ausente são distinguíveis. Reimportar o mesmo evento é idempotente. ID divergente ou colisão de janela tem motivo registrado e pode ser corrigido via novo lote. |
| 2 | **Persistência e consulta.** Com o contrato da etapa 1, guardar cadastro, janelas, alarmes, inspeções funcionais, manutenção e rejeições. Ordenar o histórico pelo fim da janela e preservar a chegada dos eventos. | Buscar qualquer ativo por ID, recuperar histórico em ordem cronológica e comparar a janela vigente com a última válida. Uma entrada fora de ordem preserva a ordem das janelas sem apagar registros anteriores. |
| 3 | **Qualidade, índice, tendência e diagnóstico.** Executar #5/#7/#8 sobre as janelas persistidas. Elaborar explicações para lacunas e perda funcional. | Reproduzir os índices dos três ativos de #6, testar os valores nos dois limiares e a idade máxima, e impedir cálculo com cobertura incompleta. Falha funcional comprovada pode ser crítica com índice nulo. Reproduzir a inclinação do PMV com suas janelas elegíveis e suprimir a tendência na falta de série suficiente. |
| 4 | **Prioridade e trilha.** Aplicar a política #11 às saídas da etapa 3 e ao contexto cadastral, registrar versões e IDs de evidência e receber decisões humanas. | Reproduzir ação, posição na fila, motivo e desempate. Registrar confirmação, ajuste ou descarte como evento com autor e horário, preservando a recomendação original. Uma atualização futura de regra deixa as avaliações anteriores consultáveis. |
| 5 | **Painel consultivo.** Usar as saídas da etapa 4 para filas, filtros e detalhes, articulados ao histórico da etapa 2. | Exibir evolução do índice, comparação entre ativos e posição esquemática por trecho/km. Permitir abrir uma recomendação e identificar as entradas, o motivo, a data, a qualidade e a versão usada. Uma lacuna aparece explicitamente e nenhum índice histórico é mostrado como atual. |
| 6 | **Demonstração e verificação.** Rodar a importação, avaliação e consulta em um ambiente local limpo usando dados de #6 e expectativas de #13. | Passar por situação normal, atenção, crítica, falha de comunicação, falha funcional confirmada e dados rejeitados. Validar a repetição do lote, os pontos de fronteira, a ordem da fila e a conferência de decisão humana. Registrar o ambiente e os resultados observados. |

## Tecnologias escolhidas para o protótipo

| Tecnologia | Uso e justificativa |
| --- | --- |
| **Python 3** | Importação e funções de validação, cálculo, diagnóstico e priorização. O módulo `csv` lê cabeçalhos e registros tabulares. Funções determinísticas com hora de avaliação explícita tornam a simulação repetível. [Python Software Foundation, CSV file reading and writing](https://docs.python.org/3/library/csv.html) |
| **SQLite e SQL** | Banco local de arquivo único para a demonstração, com consultas por ativo e instante. Usar transações para gravar o lote e os registros relacionados de forma consistente e ativar a verificação de chaves estrangeiras por conexão. Escritas concorrentes em escala exigiriam reavaliar a escolha. [SQLite, Foreign Key Support](https://www.sqlite.org/foreignkeys.html) · [SQLite, Frequently Asked Questions, item 5](https://www.sqlite.org/faq.html#q5) |
| **Streamlit** | Interface de consulta local na mesma linguagem do processamento. Usar linhas para tendências e barras para comparação. Representar a localização fictícia em gráfico por trecho e km, sem coordenadas. A interface consome os resultados já avaliados. [Streamlit, Chart elements](https://docs.streamlit.io/develop/api-reference/charts) |
| **`unittest`** | Automatizar casos por função e um fluxo integrado com banco temporário e relógio de avaliação fixo. Exercitar dados inválidos, fronteiras, idempotência e rastreio da decisão. [Python Software Foundation, Unit testing framework](https://docs.python.org/3/library/unittest.html) |

Fontes técnicas consultadas em 01/12/2026. Elas sustentam os recursos das ferramentas. A adequação ao recorte é uma decisão de projeto.

## Limites da demonstração

Os pesos, limiares e a quantidade de pontos do ajuste linear são hipóteses para a amostra sintética. Antes de adotar critérios operacionais, será preciso validar representatividade, unidades, frequência de coleta, tratamento de interrupções, redundância e custo de falsos alertas com a operação. Em particular, será preciso calibrar o índice e verificar em quanto histórico uma tendência se mantém estável.

Regras explicáveis e confirmação humana são a base do protótipo. A IA pode apoiar resumos com referência às evidências, sob revisão humana. Integrações com sistemas da Motiva, previsão validada de falha e abertura de ordens de serviço dependem de autorização, dados e validação posteriores.
