# P1 — Controles de referência

**Dataset:** Credit Card Fraud, não CICIoT2023. **Estado em 22/12/2026:** concluído, 18/18 avaliações (3 braços × 6 folds externos).

## Objetivo e execução

Estabelecer o nível de desempenho sem reamostragem e sem peso de classe: DummyClassifier (referência trivial), regressão logística (modelo linear) e LightGBM (modelo de árvores boosting). Os parâmetros dos modelos são fixos no protocolo; os limiares de decisão são ajustados somente nas probabilidades OOF da validação interna e congelados antes de predizer no fold externo. A mesma partição externa é usada por cada braço. O Dummy mede o comportamento de um classificador de referência que, nestes resultados, não identifica fraudes: F1 fraude = 0, apesar do F1 ponderado ≈ 0,9975. O resultado alerta para o risco de avaliar uma base extremamente desbalanceada somente por métricas ponderadas.

## Comparação agregada (F1-macro externo)

| Modelo | Sampler | Peso | Folds válidos | F1-macro publicado | F1-macro reproduzido | DP reproduzido | Compatível? |
|---|---|---|---:|---:|---:|---:|---|
| DummyClassifier | none | none | 6/6 | 0.4996 | 0.499583 | 0.000001 | sim |
| LogisticRegression | none | none | 6/6 | 0.8849 | 0.884876 | 0.009030 | sim |
| LightGBM | none | none | 6/6 | 0.9267 | 0.926747 | 0.007497 | sim |

Os três valores de F1-macro e os três desvios padrão reproduzidos são compatíveis com a precisão publicada. Não são provas de igualdade integral; a fonte original não contém os resultados individuais dos folds P1.

## Evidências

- [Comparação por fold](01_P1_Comparacao_fold_a_fold.csv) — 18 linhas.
- [Comparação agregada](02_P1_Comparacao_agregada.csv) — 3 linhas, valores completos.
- [Escores reproduzidos filtrados](03_P1_arm_outer_scores_filtrado.csv).
- [LEIA_ME](LEIA_ME.txt) — convenções e proveniência.
- [Artigo original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/article/artigo_tcc_v1_7.tex) e [metodologia](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/METHODOLOGY_v1_7.md).

ND = indisponível; não é zero. Os braços sem sampler e sem peso da regressão logística e do LightGBM reaparecem em P2 como âncoras, não como evidências independentes. Não selecionar um vencedor com base nos folds externos para depois anunciar a mesma estimativa como confirmação.
