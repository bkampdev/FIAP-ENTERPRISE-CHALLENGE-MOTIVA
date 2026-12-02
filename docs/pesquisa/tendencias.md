# Tendência do índice de saúde

O mesmo valor atual de H pode aparecer depois de uma queda contínua ou durante um período estável. A regressão linear simples, aprofundamento adicional da Frente 3, descreve a direção e a velocidade média da variação recente. O ajuste usa `t`, horas decorridas desde o fim da primeira janela utilizada, e `H`, o [índice de saúde observado](indice-saude.md) em pontos. Uma inclinação negativa indica queda de H no trecho observado.

## Série elegível

Usar as três últimas janelas horárias consecutivas do mesmo ativo, incluindo a mais recente, com 10 de 10 verificações válidas em cada janela, mesmo método de teste e mesma versão do índice. Usar somente registros recebidos até a avaliação. A janela mais recente precisa estar atual e as anteriores entram como históricos datados. Uma lacuna, uma manutenção que altere o funcionamento, ou a mudança de método interrompe a série comparável. O ajuste é retomado após três novas janelas comparáveis. Não preencher lacunas com zero nem repetir o último índice.

## Ajuste manual para PMV-SIM-01

Série sintética de 30/11/2026, UTC−03:00. Cada horário marca o fim de uma janela de 60 minutos e cada linha contém 10 verificações válidas de 10 previstas. Os registros são `PMV-TEL-0800`, `PMV-TEL-0900` e `PMV-TEL-1000`. A leitura de 10:00 é a mesma usada no cálculo do índice e na priorização.

| Fim da janela | t (h) | Indisponibilidade (min) | Testes falhos | H observado (pontos) | H ajustado (pontos) | Resíduo H − H ajustado (pontos) |
|---|---:|---:|---:|---:|---:|---:|
| 08:00 | 0 | 6 | 0 | 94 | 94,33 | −0,33 |
| 09:00 | 1 | 6 | 2 | 86 | 85,33 | +0,67 |
| 10:00 | 2 | 12 | 3 | 76 | 76,33 | −0,33 |

Os mínimos quadrados escolhem o intercepto `a` e a inclinação `b` da reta que minimiza a soma dos resíduos ao quadrado. No exemplo, a média dos tempos é 1 h e a média de H é 256/3 pontos. [NIST/SEMATECH, Least Squares, § 4.4.3.1](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd431.htm)

```text
b = soma((t_i − média_t) × (H_i − média_H)) / soma((t_i − média_t)^2)
b = [(−1) × (94 − 256/3) + 0 × (86 − 256/3) + 1 × (76 − 256/3)] / 2
b = −9 pontos/h
a = média_H − b × média_t = 283/3 pontos ≈ 94,33 pontos
H_ajustado(t) = 283/3 − 9 × t
H_ajustado(3) = 202/3 pontos ≈ 67,33 pontos
```

Na série observada houve duas quedas consecutivas, de 8 e 10 pontos. O indício didático de degradação é emitido quando as duas transições são de queda estrita e `b ≤ −5 pontos/h`. Esse limite supera os 4 pontos de penalidade de um teste malsucedido e, junto da exigência de duas quedas, reduz o destaque de oscilações pequenas no exercício. A marca orienta a triagem humana e pode participar da priorização da issue #11. Três janelas são o mínimo do exercício de Sprint 1.

Com três pontos igualmente espaçados, o desvio do tempo central é zero e `b = (H(2) − H(0))/2`. Fixando os extremos em 94 e 76, valores centrais hipotéticos de 94, 86 ou 76 produzem a mesma inclinação de −9 pontos/h. Só 86, entre esses três valores, satisfaz as duas quedas estritas. A avaliação do ponto central também muda o intercepto e os resíduos. Na Sprint 2, examinar os resíduos em séries mais longas ajuda a identificar estrutura temporal que a reta deixa sem explicação. [NIST/SEMATECH, avaliação do ajuste, § 4.4.4.1](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd441.htm)

## Exibição e limites

- Exibir pontos observados, intervalo de ajuste, unidade da inclinação e hora da leitura mais recente. O ponto de 11:00 com valor 67,33 é uma extrapolação ilustrativa de uma hora. Mostrar em tracejado, separado das medições. Fora de 0–100, omitir o ponto e indicar projeção fora da escala. Para ilustrar o limite, prolongar a reta até t = 11 daria 283/3 − 99 = −14/3, cerca de −4,67 pontos. Esse horizonte fica fora do exercício de uma hora. Uma janela real recebida posteriormente é avaliada pelos próprios dados.
- Quando não houver três janelas comparáveis, exibir **dados insuficientes para tendência** e a causa, preservando os pontos históricos observados. A regressão não identifica causa, prazo de quebra ou probabilidade de falha. A curto prazo, mudança de tráfego, fatores ambientais, intervenções, mudança de instrumento ou um ponto atípico podem afetar o ajuste. [NIST/SEMATECH, Linear Least Squares Regression, § 4.1.4.1](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm)
- Para avaliar um uso preditivo na Sprint 2, ampliar o histórico, identificar intervenções e falhas confirmadas, separar períodos cronologicamente e comparar o erro fora da amostra com a referência simples de manter o último H observado. O teste precisa incluir ativos e regimes comparáveis e registrar em quais deles a tendência foi útil. A série sintética demonstra o cálculo.

## Referências

- NIST/SEMATECH. *e-Handbook of Statistical Methods*, § 4.4.3.1, *Least Squares*. Fundamenta o critério de ajuste e os coeficientes. Consulta em 01/12/2026. [Seção de mínimos quadrados](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd431.htm)
- NIST/SEMATECH. *e-Handbook of Statistical Methods*, § 4.1.4.1, *Linear Least Squares Regression*. Discute sensibilidade a pontos atípicos e limites de extrapolação. Consulta em 01/12/2026. [Seção de regressão linear](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm)
- NIST/SEMATECH. *e-Handbook of Statistical Methods*, § 4.4.4.1, *How can I assess the sufficiency of the functional part of the model?*. Fundamenta a inspeção de resíduos para avaliar o ajuste. Consulta em 01/12/2026. [Seção de avaliação do modelo](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd441.htm)
