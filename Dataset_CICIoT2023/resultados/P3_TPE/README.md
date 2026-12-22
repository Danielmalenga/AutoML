# P3 — Otimização conjunta com Optuna TPE

**Dataset:** Credit Card Fraud. **Estado em 22/12/2026:** concluído; 6/6 folds externos e 180/180 trials. O JSON da campanha indica `COMPLETED`.

## Objetivo

Avaliar Tree-structured Parzen Estimator (TPE), que usa resultados de trials anteriores para orientar a proposta de novas configurações. Busca conjunta do sampler (7 opções), parâmetros, modelo (regressão logística ou LightGBM), peso de classe e seus hiperparâmetros condicionais. O limiar não é escolhido no fold externo: cada trial otimiza o limiar por repetição interna a partir das previsões out-of-fold (OOF), numa grade de 0,05 a 0,95, passo 0,01. A função-objetivo é a média do F1-macro interno entre repetições; depois do melhor trial, a mediana dos limiares escolhidos internamente é congelada para avaliação externa. O protocolo registra ainda o resultado com limiar fixo 0,5 e o limiar alternativo obtido das probabilidades OOF agrupadas. 30 trials × 6 folds; seed 20261117; 3 folds × 2 repetições tanto no loop externo como no interno.

## Resultados agregados

| Métrica | Benchmark publicado | Reprodução |
|---|---:|---:|
| Média F1-macro | 0,930231 | 0,9316036157883253 |
| DP F1-macro | 0,006973 | 0,005835425504500359 |
| F1 ponderado | 0,999548 | 0,9995582024151186 |
| F1 fraude | 0,860681 | 0,863421682938017 |
| AP | 0,852277 | 0,8551369502053681 |
| ROC-AUC | 0,979588 | 0,9800074788799734 |
| F1-macro no limiar fixo 0,5 | ND | 0,9228130608924732 |

Diferença média aproximada de F1-macro: +0,0013726157883253 (cerca de +0,1373 ponto percentual). Não há equivalência numérica na precisão publicada, nem inferência confirmatória de superioridade. O benchmark de referência arredonda números por fold; apenas o fold 1 coincide na precisão de Macro-F1 publicada. LightGBM foi selecionado em todos os folds reproduzidos. O fold 2 mudou de sampler (ROS para SMOTETomek); aparecem diferenças de limiares e de configurações selecionadas. Não atribuir essas diferenças a um mecanismo sem comparar código, imagem, seeds, histórico de trials e recursos.

## Comparação por fold

| Fold | Sampler publicado | Sampler reproduzido | Limiar publicado | Limiar reproduzido | Macro-F1 publicado | Macro-F1 reproduzido |
|---:|---|---|---:|---:|---:|---:|
| 1 | RandomOverSampler | RandomOverSampler | 0.565 | 0.565 | 0.9257 | 0.925684657 |
| 2 | RandomOverSampler | SMOTETomek | 0.415 | 0.79 | 0.9376 | 0.934830902 |
| 3 | SMOTE | SMOTE | 0.850 | 0.905 | 0.9199 | 0.924123284 |
| 4 | none | none | 0.730 | 0.915 | 0.9275 | 0.932886440 |
| 5 | RandomOverSampler | RandomOverSampler | 0.660 | 0.595 | 0.9348 | 0.932326531 |
| 6 | none | none | 0.835 | 0.835 | 0.9359 | 0.939769881 |

## Auditoria e limitações

O sumário registra 886 eventos de auditoria e `sampler_audit_all_train_only=true`. O resultado certifica o status registrado pelo runner, não uma nova auditoria independente dos IDs completos nesta publicação. `fresh_independent_test_available=false`: a base já foi examinada em R8 e v1.6; a seleção interna evita o uso do fold externo na busca v1.7, mas não transforma o resultado em teste historicamente intocado.

## Evidências

- [Comparação por fold](01_P3_TPE_Comparacao_fold_a_fold.csv).
- [Comparação agregada](02_P3_TPE_Comparacao_agregada.csv).
- [Folds externos e hiperparâmetros](03_P3_TPE_nested_outer_folds.csv).
- [Sumário original da reprodução](04_P3_TPE_campaign_summary.json).
- [LEIA_ME](LEIA_ME.txt), [resultados de referência](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/RESULTS_v1_7.md) e [tabelas por fold](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/article/tabelas_originais.tex).

A comparação entre TPE e RandomSampler da própria reprodução só deve ser fechada quando os seis folds Random estiverem concluídos e auditados.
