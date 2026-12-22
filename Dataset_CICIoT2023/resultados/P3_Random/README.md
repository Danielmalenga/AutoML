# P3 — Busca aleatória (Optuna RandomSampler)

**Estado em 22/12/2026 às 18h04 BRT:** em execução, 102/180 trials (56,67%) e 3/6 folds externos concluídos. O quarto fold estava ativo. Não foi localizada evidência posterior de `run_completed.json` ou resultado final.

RandomSampler sorteia configurações do mesmo espaço condicional usado por TPE, sem aprender a proposta a partir dos escores anteriores. Para uma comparação justa, preservar as partições, a inicialização, a seed, o objetivo F1-macro e o orçamento de 30 trials por fold. O desempenho externo não é usado para escolher hiperparâmetros ou limiares.

| Fold completo | Sampler selecionado | Modelo | Limiar | F1-macro (log) |
|---:|---|---|---:|---:|
| 1 | RandomOverSampler | LightGBM | 0,64 | 0,93367 |
| 2 | SMOTETomek | LightGBM | 0,81 | 0,93483 |
| 3 | SMOTE | LightGBM | 0,60 | 0,91045 |

Fonte: [registro parcial de 22/12](../p3_random_parcial_2026-12-22.csv) (precisão exibida no terminal, não arquivo final). Registro anterior às 15h09 BRT: 71/180 trials e 2/6 folds; marcador de conclusão ausente. O início foi reportado aproximadamente às 07h08 BRT.

Referência externa original, **não resultado da nossa reprodução**: F1-macro 0,930290 ± 0,010027; 180/180 trials ([relatório original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/RESULTS_v1_7.md)). O benchmark publicou diferença média pareada TPE − Random de −0,000060. Não comparar resultados parciais com seis folds completos como se fossem equivalentes.

Próxima etapa: coletar o sumário final, escores por fold, logs de trials e auditoria; verificar conclusão, preservar hashes e calcular a diferença TPE − Random fold a fold usando precisão integral. Registrar duração, falhas, configurações e uso de recursos sob o mesmo orçamento.
