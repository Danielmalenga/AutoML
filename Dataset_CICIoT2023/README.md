# Dataset CICIoT2023 — reprodutibilidade experimental AutoML

**Status:** pesquisa em andamento — registro inicial de 22/12/2026.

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
| P1 original | 18/18 avaliações concluídas |
| P2 original | 120/168 concluídas; 48 timeouts |
| P3_TPE original | 6/6 folds; 180/180 trials |
| P3_Random original | Em execução; 102/180 trials e 3/6 folds às 18h04 BRT |
| P4 e P5 originais | Pendentes |
| Base CICIoT2023 definitiva | Recuperada, salva no Google Drive e validada por SHA-256 |
| Transferência da base ao WSL2 | Arquivos presentes; validação SHA-256 pendente |
| Conexão dos notebooks ao WSL2 | Pendente de confirmação |
| Adaptação e treinamento CICIoT2023 | Planejados; não executados neste registro |

## Organização

- [Metodologia e critérios de adaptação](docs/metodologia.md)
- [Ambientes e execução](docs/ambientes.md)
- [Diário de 21/12/2026](diario/2026-12-21.md)
- [Diário de 22/12/2026](diario/2026-12-22.md)
- [Metadados da base definitiva](dados/manifesto_referencia.json)
- [Notebooks](notebooks/README.md)
- [Scripts](scripts/README.md)
- [Resultados de referência](resultados/README.md)

A base de 6,31 GiB, ambientes virtuais, logs brutos e modelos treinados não são versionados no Git. O dataset público deve ser obtido da fonte oficial e tratado conforme o procedimento documentado, respeitando suas condições de uso. A cópia experimental é armazenada separadamente e identificada por SHA-256.

## Como documentar cada nova execução

Registrar data e fuso horário, fase, commit, configuração, versão das dependências, hash do dataset e das divisões, recursos, comandos executados, estado, resultados, falhas e alterações metodológicas. Não publicar tokens, senhas, dados pessoais ou paths privados. Não modificar o histórico de resultados anteriores a fim de ocultar falhas.
