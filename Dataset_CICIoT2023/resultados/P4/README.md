# P4 — Painel de ferramentas AutoML

**Reprodução local em 22/12/2026:** pendente. Nenhum resultado reproduzido foi apresentado.

## Objetivo e desenho

Comparar oito workflows completos (AutoGluon, FLAML, TPOT, PyCaret, H2O, LazyPredict, Auto-sklearn e Auto-PyTorch) no mesmo conjunto de seis folds externos: 48 avaliações. O teto protocolar de cada execução é 2 CPUs, 8 GiB e 900 s por ferramenta/fold, incluindo busca interna e refit; até 100 s por ajuste interno e 180 s reservados ao refit. As estratégias nativas podem ter catálogos, objetivos internos, ensembles e regras de seleção diferentes; isso faz parte do tratamento. Cada ferramenta obtém escores internos para seleção do limiar e refaz ajuste para o fold externo. PyCaret usa ainda holdout dentro do treino recebido; a linhagem desse holdout e de sua CV precisa ser auditada.

## Benchmark original (para comparação futura, não reprodução)

| Ferramenta | Folds com score | Macro-F1 médio condicional | Observação |
|---|---:|---:|---|
| AutoGluon | 4/6 | 0,911394 | 2 falhas |
| FLAML | 6/6 | 0,907746 | — |
| H2O | 6/6 | 0,776936 | — |
| Auto-PyTorch | 6/6 | 0,763837 | DP 0,373491; incluiu fold degenerado |
| Auto-sklearn | 0/6 | ND | docker_exit_1 |
| LazyPredict | 0/6 | ND | timeouts |
| PyCaret | 0/6 | ND | timeouts |
| TPOT | 0/6 | ND | timeouts |

Fonte: [relatório original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/RESULTS_v1_7.md). 22/48 scores e 26 falhas no benchmark publicado. As médias sobre folds válidos não substituem a taxa de conclusão; não imputar scores, não ocultar falhas. 

## Próxima etapa

Executar o runner original `src/run_automl_panel.py` conforme o compromisso; registrar imagens, versões, scores, tempos, falhas, uso de recursos e relatório de verificação. No script original deste commit, P5 precede P4. Não iniciar concorrência não planejada com P3_Random em andamento. A adaptação ao CICIoT2023 exigirá revisão de viabilidade e orçamento antes de executar.
