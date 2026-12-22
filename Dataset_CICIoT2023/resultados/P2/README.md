# P2 — Ablação de balanceamento e pesos de classe

**Dataset:** Credit Card Fraud. **Estado em 22/12/2026:** painel executado com sucesso parcial — 120/168 avaliações com métricas (71,43%); 48/168 timeouts (28,57%). O benchmark de referência concluiu as 168.

## Pergunta experimental

Separar o efeito de reamostragem e do peso de classe usando regressão logística e LightGBM. São 2 modelos × 7 samplers × 2 opções de peso × 6 folds externos = 168 avaliações. O tratamento sem sampler preserva a distribuição; RandomOverSampler duplica amostras minoritárias; SMOTE interpola vizinhos minoritários; ADASYN concentra a síntese nas regiões difíceis; BorderlineSMOTE prioriza fronteiras; SMOTEENN combina síntese com limpeza por vizinhos; SMOTETomek combina síntese com remoção de pares Tomek. `class_weight=balanced` altera pesos da função de treinamento, não a contagem de registros. Proporção e vizinhos são fixados no protocolo para isolar efeitos. Ajustes e reamostragem ocorrem somente no treino; limiar é escolhido no OOF interno.

## Comparação agregada (todas as 28 condições)

| Modelo | Sampler | Peso | Folds válidos | F1-macro publicado | F1-macro reproduzido | DP reproduzido | Compatível? |
|---|---|---|---:|---:|---:|---:|---|
| LogisticRegression | none | none | 6/6 | 0.8849 | 0.884876 | 0.009030 | sim |
| LogisticRegression | none | balanced | 6/6 | 0.7562 | 0.756240 | 0.017181 | sim |
| LogisticRegression | RandomOverSampler | none | 6/6 | 0.8895 | 0.889457 | 0.009377 | sim |
| LogisticRegression | RandomOverSampler | balanced | 6/6 | 0.7567 | 0.756609 | 0.016643 | não |
| LogisticRegression | SMOTE | none | 6/6 | 0.8905 | 0.890484 | 0.010004 | sim |
| LogisticRegression | SMOTE | balanced | 6/6 | 0.6976 | 0.697597 | 0.016246 | sim |
| LogisticRegression | ADASYN | none | 6/6 | 0.8496 | 0.849646 | 0.021358 | sim |
| LogisticRegression | ADASYN | balanced | 6/6 | 0.5933 | 0.593305 | 0.004856 | sim |
| LogisticRegression | BorderlineSMOTE | none | 6/6 | 0.8738 | 0.873838 | 0.011079 | sim |
| LogisticRegression | BorderlineSMOTE | balanced | 6/6 | 0.7241 | 0.724144 | 0.052535 | sim |
| LogisticRegression | SMOTEENN | none | 0/6 | 0.8897 | ND | ND | ND |
| LogisticRegression | SMOTEENN | balanced | 0/6 | 0.6920 | ND | ND | ND |
| LogisticRegression | SMOTETomek | none | 0/6 | 0.8905 | ND | ND | ND |
| LogisticRegression | SMOTETomek | balanced | 0/6 | 0.6976 | ND | ND | ND |
| LightGBM | none | none | 6/6 | 0.9267 | 0.926747 | 0.007497 | sim |
| LightGBM | none | balanced | 6/6 | 0.9277 | 0.927741 | 0.005705 | sim |
| LightGBM | RandomOverSampler | none | 6/6 | 0.932395 | 0.932395 | 0.007987 | sim |
| LightGBM | RandomOverSampler | balanced | 6/6 | 0.9276 | 0.927645 | 0.006853 | sim |
| LightGBM | SMOTE | none | 6/6 | 0.929472 | 0.929472 | 0.006147 | sim |
| LightGBM | SMOTE | balanced | 6/6 | 0.9239 | 0.923898 | 0.005332 | sim |
| LightGBM | ADASYN | none | 6/6 | 0.9251 | 0.925114 | 0.004977 | sim |
| LightGBM | ADASYN | balanced | 6/6 | 0.9171 | 0.917101 | 0.006696 | sim |
| LightGBM | BorderlineSMOTE | none | 6/6 | 0.9225 | 0.922492 | 0.009197 | sim |
| LightGBM | BorderlineSMOTE | balanced | 6/6 | 0.9201 | 0.920126 | 0.007378 | sim |
| LightGBM | SMOTEENN | none | 0/6 | 0.9224 | ND | ND | ND |
| LightGBM | SMOTEENN | balanced | 0/6 | 0.9117 | ND | ND | ND |
| LightGBM | SMOTETomek | none | 0/6 | 0.9295 | ND | ND | ND |
| LightGBM | SMOTETomek | balanced | 0/6 | 0.9239 | ND | ND | ND |

DP = desvio padrão descritivo; valores reproduzidos nesta tabela foram arredondados a seis casas, mantendo os valores originais com a precisão de cada fonte. O CSV agregado conserva números completos e flags de compatibilidade baseados na precisão da fonte, não na tabela arredondada.

## Diagnóstico

- 20/28 condições têm 6/6 folds válidos. Em 19/20, Macro-F1 é compatível com a precisão reportada; a regressão logística + RandomOverSampler + peso balanceado diverge (`0,7567` publicado versus `0,7566088664387777` reproduzido; diferença aproximada −0,00009113356). Não ocultar esta diferença.
- LightGBM + RandomOverSampler sem peso: média 0,9323950420405884 e DP 0,007987304281301838; referência 0,932395 ± 0,007987.
- LightGBM + SMOTE sem peso: média 0,9294715432475615 e DP 0,00614688795091775; referência 0,929472 ± 0,006147.
- As oito condições com SMOTEENN/SMOTETomek falharam nos seis folds, para ambos os modelos e ambos os pesos. Mensagem registrada: `ArmTimeout: 900-second paired-arm outer-fold budget exceeded`. É evidência de esgotamento do orçamento de 900 segundos por avaliação, não de desempenho ruim do classificador.
- Não imputar zero nem calcular média para as condições inteiramente falhas. Não atribuir a causa dos timeouts exclusivamente ao hardware sem medidas adicionais. Uma nova execução com orçamento diferente constitui um protocolo distinto.

## Evidências

- [Comparação por fold](01_P2_Comparacao_fold_a_fold.csv) — 168 linhas incluindo falhas.
- [Comparação agregada](02_P2_Comparacao_agregada.csv) — 28 condições.
- [Escores reproduzidos filtrados](03_P2_arm_outer_scores_filtrado.csv).
- [LEIA_ME](LEIA_ME.txt).
- [Tabelas originais](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/article/tabelas_originais.tex), [relatório original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/RESULTS_v1_7.md).

Os números P1/P2 publicados não permitem comparação original-reprodução individual de cada fold. As comparações pareadas entre braços da própria reprodução permanecem possíveis quando ambos têm score válido.
