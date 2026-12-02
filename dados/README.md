# Dados sintéticos da Sprint 1

O conjunto de demonstração do CMA usa equipamentos fictícios e marcos quilométricos da rodovia demonstrativa SIM-01. O cadastro usa referência linear por trecho e km, sem coordenadas geográficas.

| Arquivo | Conteúdo |
| --- | --- |
| `ativos_simulados.csv` | Cadastro por `ativo_id`, com tipo, localização fictícia, criticidade justificada e origem. |
| `historico_simulado.csv` | Telemetria, alarmes, inspeções e manutenção. Use `ativo_id` para consultar o cadastro e `evento_id` para rastrear cada ocorrência. |

Os arquivos usam UTF-8, vírgula e cabeçalho. Importe os identificadores como texto e interprete as datas com offset. Um campo vazio indica medida desconhecida em telemetria ou campo não aplicável em um evento pontual. Zero é um número observado. O cadastro foi mantido em CSV para compartilhar o formato tabular do histórico. O dicionário foi consolidado na documentação para que tipos, unidades, domínios e regras de ingestão fiquem juntos.

- [Dicionário e organização dos dados](../docs/pesquisa/dados.md)
- [Issue #6, registros simulados e cenários](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/6)
- [Issue #13, validação integrada](https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA/issues/13)
