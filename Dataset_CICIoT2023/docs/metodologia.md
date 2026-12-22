# Metodologia e compromissos de reprodutibilidade

## Referência metodológica

Benchmark v1.7, commit `99f1f5bc557622489f230cbc7085106df0e23201`.
O protocolo original utiliza seis folds externos (3 × 2 repetições) e seis folds internos por fold externo (3 × 2). Em P3 são 30 trials por fold externo para cada otimizador, totalizando 180. Métrica principal: F1-Macro. O split de armazenamento original de 80/20 é reunido antes da validação aninhada, não constituindo teste independente. Não introduzir um teste independente sem registrar a mudança de protocolo.

## Fases

- P0: preparação, proveniência, congelamento e auditoria dos dados/splits, compromisso de protocolo e preflight.
- P1: modelos de referência.
- P2: balanceamento e pesos de classe.
- P3: Optuna TPE e RandomSampler; mesmos folds, espaço de busca e orçamento no mesmo dataset.
- P4: comparação de ferramentas AutoML.
- P5: robustez temporal.
- P6: integração e verificação global (resultados e falhas, efeitos pareados, recursos e limitações).

O [roteiro detalhado](reproducao_v1_7.md) registra os comandos originais e critérios por etapa. A ordem efetiva no script fixado coloca P5 antes de P4. O resultado de 80/20 + CV=3 do pipeline anterior da dissertação não deve ser confundido com a nested CV repetida aqui.

## Adaptação CICIoT2023 — decisões ainda a validar

- Preservar a base única definitiva e seus identificadores; usar os 39 preditores, sem incluir rótulo original ou identificador nos atributos de entrada.
- Manter Benign=0 e Malicious=1. F1-Macro é a métrica principal; F1 da classe minoritária deve considerar Benign. Métricas por classe devem ser explicitadas.
- A razão minoria/maioria é aproximadamente 0,05475. O limite inferior 0,03 do espaço de busca original para oversampling pode ser inválido. Definir espaço válido a partir dos folds de treino, antes de congelar o novo protocolo.
- Ajustar o normalizador e reamostrar exclusivamente o treino de cada divisão. Fixar as divisões por ID, auditar disjunção, suporte de classe e hashes.
- O P5 requer cronologia verificável; IAT e ID não substituem timestamp absoluto. Não declarar P5 reprodutível sem recuperar metadados temporais.
- Avaliar risco de leakage entre registros derivados de uma mesma captura. Avaliação por grupos de captura é um protocolo distinto, dependente de proveniência confiável.
- Avaliar memória e tempo por algoritmo. A matriz de atributos float64 tem cerca de 6,12 GiB, sem índices, cópias, reamostragem ou modelo; os limites originais de 8 GiB/2 CPUs podem ser insuficientes.
- Criar compromisso experimental próprio da adaptação, com hash dos dados, código, configuração e folds. Comparar resultados com suas condições declaradas; não apresentar a adaptação como reprodução numérica do Credit Card Fraud.

## Estado

Ver [plano detalhado de adaptação e política de armazenamento](adaptacao_ciciot2023.md). A adaptação é um plano de trabalho. Até 22/12/2026 não foi validada por treinamento integral do CICIoT2023 neste novo protocolo.
