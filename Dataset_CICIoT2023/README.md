# Dataset CICIoT2023 — reprodutibilidade experimental AutoML

**Status:** pesquisa em andamento — atualização de 22/12/2026 com evidências comparativas dos experimentos P1, P2 e P3 TPE.

## Objetivo

Reproduzir o benchmark AutoML Credit Card Fraud v1.7 e estudar a aplicação de seu protocolo ao CICIoT2023 para detecção de tráfego malicioso.

- Referência: [automl-credit-card-fraud-benchmark](https://github.com/zz4fap/automl-credit-card-fraud-benchmark).
- Commit de referência: `99f1f5bc557622489f230cbc7085106df0e23201`.
- Separar a reprodução original (Credit Card Fraud) da adaptação científica (CICIoT2023).
- Preservar evidências, registrar decisões, diferenças, falhas e resultados sem confundir experimentos distintos.

## Estado da pesquisa

| Atividade | Estado em 22/12/2026 |
|---|---|
| Preparação do Credit Card Fraud e validação das divisões originais | Concluídas |
| P1 original | 18/18 avaliações; 3/3 médias Macro-F1 compatíveis na precisão publicada |
| P2 original | 120/168 com métricas; 48 timeouts; 19/20 condições válidas compatíveis |
| P3_TPE original | 6/6 folds; 180/180 trials; Macro-F1 médio 0,9316036157883253 (referência publicada 0,930231) |
| P3_Random original | Em execução; 102/180 trials e 3/6 folds às 18h04 BRT |
| P4 e P5 originais | Pendentes |
| Base CICIoT2023 definitiva | Recuperada, salva no Google Drive e validada por SHA-256 |
| Transferência da base ao WSL2 | Concluída; SHA-256 da matriz confirmado (`OK`) |
| Conexão dos notebooks ao WSL2 | Concluída; execução de células e acesso ao Docker confirmados em ambos |
| Adaptação e treinamento CICIoT2023 | Planejados; não executados neste registro |

## Organização

- [Roteiro completo: P0 a P6, comandos originais e metodologia](docs/reproducao_v1_7.md)
- [Adaptação experimental ao CICIoT2023](docs/adaptacao_ciciot2023.md)
- [Metodologia e critérios de adaptação](docs/metodologia.md)
- [Ambientes e execução](docs/ambientes.md)
- [Diário de 21/12/2026](diario/2026-12-21.md)
- [Diário de 22/12/2026](diario/2026-12-22.md)
- [Metadados da base definitiva](dados/manifesto_referencia.json)
- [Notebooks](notebooks/README.md)
- [Scripts](scripts/README.md)
- [Resultados e comparações dos experimentos](resultados/README.md)
- [Manifesto SHA-256 dos 13 arquivos dos anexos P1, P2 e P3 TPE](resultados/manifesto_anexos_2026-12-22.json)

A base de 6,31 GiB, ambientes virtuais, logs brutos e modelos treinados não são versionados no Git. O dataset público deve ser obtido da fonte oficial e tratado conforme o procedimento documentado, respeitando suas condições de uso. A política acordada em 22/12/2026 mantém a base definitiva no Google Drive e no WSL2, com cópia de execução identificada por SHA-256. O envio ao GitHub foi descartado; a verificação da matriz local retornou `OK`, conforme registro atualizado no diário. O manifesto de recuperação está presente, mas não recebeu verificação de hash nesta etapa.

## Como documentar cada nova execução

Registrar data e fuso horário, fase, commit, configuração, versão das dependências, hash do dataset e das divisões, recursos, comandos executados, estado, resultados, falhas e alterações metodológicas. Não publicar tokens, senhas, dados pessoais ou paths privados. Não modificar o histórico de resultados anteriores a fim de ocultar falhas.
