# P5 — Robustez temporal

**Reprodução local em 22/12/2026:** pendente. Nenhum resultado reproduzido foi apresentado.

O objetivo é avaliar estabilidade quando o treinamento usa apenas observações anteriores ao período de avaliação. O protocolo de referência congela três janelas externas forward-chaining e preserva timestamps iguais no mesmo lado da divisão; seleção e limiar usam apenas períodos internos anteriores. Três procedimentos predefinidos × três janelas = 9 avaliações, com teto de 900 s por avaliação. Não misturar métricas temporais com os folds estratificados P1–P4.

## Benchmark original (referência)

| Procedimento | Janela 1 | Janela 2 | Janela 3 |
|---|---:|---:|---:|
| Regressão logística sem sampler | 0,826138 | 0,854376 | 0,855989 |
| LightGBM sem sampler | 0,882725 | 0,883717 | 0,898434 |
| LightGBM + SMOTE | 0,842787 | 0,912959 | 0,907034 |

Macro-F1: 9/9 avaliações concluídas na publicação original, **não na reprodução local**. Fonte: [resultados de referência](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/RESULTS_v1_7.md).

## Próxima etapa

Executar `src/run_temporal_panel.py` no ambiente original após P3_Random, verificar splits e coletar escores por janela. Para CICIoT2023, a elegibilidade temporal depende de metadados com cronologia verificável (timestamp absoluto/ordem original confiável das capturas); o atributo IAT (intervalo entre chegadas) e o identificador sequencial não comprovam cronologia. Se indisponíveis, registrar P5 como não aplicável ao dataset adaptado até recuperar a proveniência temporal.
