# Arquitetura proposta do CMA

![Fluxo do CMA. Arquivos sintéticos alimentam validação e histórico. A qualidade determina se é possível calcular o índice, e o diagnóstico distingue lacunas de falha funcional confirmada. Recomendações chegam ao painel com trilha de evidências e decisão humana.](arquitetura-cma.svg)

[Fonte editável](arquitetura-cma.drawio) · [Imagem PNG](arquitetura-cma.png)

1. **Aquisição e validação.** Importar `dados/ativos_simulados.csv` e `dados/historico_simulado.csv` em lote. Vincular entradas por `ativo_id`, manter `evento_id` estável e normalizar os instantes. A chave da janela de telemetria combina ativo e fim da janela. Reaplicar um evento idêntico preserva o histórico. Valores inválidos e colisões de conteúdo ou janela ficam em quarentena, com lote, arquivo, linha e motivo para correção e nova importação.
2. **Histórico e qualidade.** Manter cadastro, telemetria, alarmes, inspeções funcionais e manutenção consultáveis. Guardar o fim da janela e a hora de registro. Registrar lacunas e atraso mesmo que a estrutura esteja válida. A janela demonstrativa tem 60 minutos, exige 10 verificações válidas e pode ter até 60 minutos de idade no instante de avaliação. O zero medido é preservado e o dado ausente permanece ausente.
3. **Índice, tendência e diagnóstico.** Calcular o índice somente com entradas elegíveis. Avaliar a tendência com histórico suficiente e mostrar lacunas. Falha funcional comprovada tem precedência. Com dados suficientes e na ausência dessa evidência, aplicar os limiares ao índice sem arredondamento: normal a partir de 80, atenção de 50 até menos de 80 e crítica abaixo de 50. Silêncio de comunicação isolado pede inspeção de telemetria, com índice nulo e condição indeterminada.
4. **Priorização e decisão.** Usar condição, risco qualitativo e criticidade para produzir recomendação justificada. Registrar ID da recomendação, ativo, janela de referência, instante da avaliação, versão da fórmula, do diagnóstico e da política, IDs das evidências, qualidade, índice, condição, risco, criticidade, prioridade, ação e motivo. Preservar o contexto usado, como a criticidade vigente, para reproduzir a avaliação após alterações cadastrais.
5. **Consulta operacional.** O painel lê as saídas persistidas, exibe histórico, índice comparável, localização fictícia e justificativa. A confirmação, o ajuste ou o descarte humano gera um evento vinculado à recomendação com autor, instante e motivo, preservando o resultado original. Resultados de inspeção podem voltar ao histórico como novos eventos.

## Exemplo de rastreabilidade

Às 10h05 de 30/11/2026, o SAT tem índice 10 pela janela `SAT-TEL-1000`. A inspeção `SAT-INSP-1000` confirma perda funcional com canal ativo. O diagnóstico é crítico, a ação é priorizar atendimento (P1) e o alarme `SAT-ALR-1000` é contexto. O painel permite consultar as duas evidências e o motivo da recomendação. Às 11h05, a janela `PMV-TEL-1100` tem 0 de 10 verificações válidas. A decisão é inspecionar o canal (P3), com condição indeterminada e índice atual nulo. O índice 76 da janela anterior continua no histórico às 10h00.

O desenho detalha o fluxo do [escopo da Sprint 1](../escopo.md). Os exemplos usam a política proposta para os dados sintéticos.

## Exportação das imagens

Para atualizar as imagens, abrir a fonte editável no draw.io e exportar a mesma página em SVG (tema claro) e PNG (escala 200%). [draw.io, formatos de exportação, consultado em 01/12/2026](https://www.drawio.com/docs/manual/export/export-diagram/)
