# Registro de validação dos ambientes experimentais — Colab e WSL2

**Data:** 22/12/2026 (horário de São Paulo, UTC−03:00)  
**Resultado:** 6 de 6 verificações concluídas (100%).  
**Fonte:** saídas das células diagnósticas dos dois notebooks e captura da síntese apresentada pelo pesquisador.

## 1. Validação dos ambientes

| Indicador | Máquina 1 — Credit Card Fraud | Máquina 2 — CICIoT2023 |
|---|---|---|
| Hostname | Mesmo host WSL2 (omitido) | Mesmo host WSL2 (omitido) |
| Sistema | WSL2, Linux 6.18.33.2-microsoft-standard-WSL2, x86_64 | WSL2, Linux 6.18.33.2-microsoft-standard-WSL2, x86_64 |
| Python | 3.10.12 | 3.10.12 |
| Jupyter Notebook | 7.6.6 | 7.6.6 |
| Jupyter Server | 2.21.3 | 2.21.3 |
| Docker | 29.10.2 (build 57d3ebd) | 29.10.2 (build 57d3ebd) |
| Porta | 8891 | 8892 |
| Inicialização (BRT) | 19:34:30 | 19:26:11 |
| Diretório experimental | `Maquina_1_CreditCardFraud` | `Maquina_2_CICIoT2023` |
| Execução de células | Validada | Validada |
| Acesso ao Docker | Validado | Validado |

## 2. Checklist definitivo de conexão

- [x] Conexão do Colab da Máquina 1.
- [x] Conexão do Colab da Máquina 2.
- [x] Execução de células no WSL2.
- [x] Acesso ao Docker pelos dois notebooks.
- [x] Verificação dos diretórios experimentais distintos.
- [x] Presença do container da Máquina 3 em execução no momento da verificação.

**6/6 (100%)** — progresso da validação de conexão, não progresso dos treinamentos.

## 3. Recursos e preservação da campanha original

| Recurso compartilhado | Valor observado |
|---|---:|
| Processadores | 8 |
| RAM total | 15 GiB |
| RAM em uso | 1,4 GiB |
| RAM disponível | 13 GiB |
| Swap total | 4 GiB |
| Swap em uso | 0 GiB |

Os dois notebooks visualizaram o mesmo container de controle `f1macro-v17-control:review`, ativo havia 13 horas no instante observado. Não se inferiu avanço adicional de folds/trials ou conclusão de P3_Random. Os servidores e diretórios são distintos, mas o venv, Docker Engine, permissões e recursos físicos são compartilhados. Nenhum novo treinamento foi confirmado nesta etapa.

## 4. Evidência e escopo

O resultado é um registro textual fiel às evidências enviadas pelo pesquisador, não uma reexecução autônoma dos diagnósticos. Por segurança do repositório público, não foram publicados tokens, hostname particular, caminhos absolutos pessoais nem a captura original que contém o hostname. A renovação dos tokens foi recomendada, sem confirmação de execução.

Próxima etapa: verificar o commit de referência e adaptar o código ao CICIoT2023 em uma cópia separada, preservando o protocolo experimental e a base definitiva.

Ver [ambientes experimentais](ambientes.md), [diário de 22/12/2026](../diario/2026-12-22.md) e [metodologia](metodologia.md).
