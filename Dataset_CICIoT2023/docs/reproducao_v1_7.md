# Reprodução original AutoML Credit Card Fraud v1.7 — roteiro experimental e histórico

**Período documentado:** 21–22/12/2026 (BRT, America/Sao_Paulo). **Commit de referência:** `99f1f5bc557622489f230cbc7085106df0e23201`. [Repositório de origem](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/tree/99f1f5bc557622489f230cbc7085106df0e23201).

Este documento registra a reprodução do benchmark original, em separado da adaptação futura ao CICIoT2023. Os comandos abaixo são a sequência dos scripts originais consultados no commit fixado; são um roteiro de referência, não um log literal completo de tudo que foi digitado. Os resultados reproduzidos são evidenciados pelos anexos, pelos registros de terminal consolidados no diário e pelo histórico da pesquisa. Não foram executados treinamentos novos para produzir este documento.

## P0 — instalação, dados, divisões, compromisso e infraestrutura

### 1. Preparar o ambiente

No Colab hospedado, em 21/12, foi identificado Python padrão 3.13.18 (Ubuntu 24.04.5). O script exige Python 3.10 e Docker com daemon e Compose v2. Após a ocorrência de `Python 3.10 não encontrado: python3.10`, foi instalado Python 3.10.22 usando o PPA deadsnakes e criado ambiente virtual específico do projeto. Foram utilizadas as dependências bloqueadas em `requirements-lock.txt` (entre elas scikit-learn 1.3.2, numpy 1.26.4, pandas 2.1.4, scipy 1.11.4, Optuna 4.9.0, imbalanced-learn 0.12.4 e LightGBM 4.6.0). A instalação de Python/venv não substitui Docker; a execução da campanha original está no WSL2/Docker. Os dois notebooks hospedados foram iniciados em runtimes separados; as conexões a Jupyter local permanecem planejadas.

Comandos de referência na raiz do clone:

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-lock.txt
```

### 2. Reconstruir a base original

```bash
python src/prepare_data.py
```

A origem é o arquivo credit-card fraud de referência (`data/source/archive.zip`), com 284.807 registros brutos; a preparação elimina duplicatas exatas e preserva IDs e hashes, gerando 283.726 registros, dos quais 473 fraudes (1.081 registros removidos). O ID não é preditor. O split de armazenamento 80/20 da referência é reunido antes do nested CV; **não confundir com teste independente**.

### 3. Congelar e auditar as divisões

```bash
python src/freeze_splits.py
python src/audit_splits.py
```

O registro de 21/12 indica auditoria PASS: seis folds externos estratificados (3 × 2 repetições), 36 folds internos (seis por fold externo) e três janelas temporais externas. O congelamento garante IDs e partições iguais para todos os braços e a auditoria verifica disjunção, cobertura e hashes.

```mermaid
flowchart TD
    A["Credit Card Fraud deduplicado: 283.726"] --> B["CV externa: 3 folds × 2 repetições"]
    B --> C["Treino do fold externo"]
    B --> D["Avaliação externa reservada"]
    C --> E["CV interna: 3 folds × 2 repetições"]
    E --> F["Ajustar transformações/sampler no treino interno; obter probabilidades OOF"]
    F --> G["Selecionar configuração e limiar apenas internamente"]
    G --> H["Refit no treino externo"]
    H --> I["Avaliar no fold externo"]
    D --> I
    I --> J["Repetir pelos seis folds; reportar métricas e falhas"]
```

### 4. Recomprometer o protocolo e construir as imagens

A referência exige hashes dos arquivos do protocolo, código, splits e receitas Docker e não aceita reaproveitar compromisso de outro build. Antes de rodar uma **nova** campanha, a sequência original é:

```bash
python src/commit_protocol.py --acknowledge-historical-exposure --recommit-before-any-run
docker compose build control autogluon flaml tpot pycaret h2o lazypredict autosklearn autopytorch
python src/preflight_campaign.py
python src/probe_tool_images.py
```

A flag de exposição histórica reconhece que a base já foi usada em R8 e v1.6. O preflight registra recursos, ambiente e identidade das imagens; os probes verificam contratos de score e amostragem em dados sintéticos. Os comandos e manifestos da referência não equivalem à confirmação independente de cada probe em nossa máquina; preservar os respectivos artefatos locais quando exportados. O histórico informa execução em Docker/WSL2 com limite de 2 CPUs e 8 GiB no container de controle. A identidade integral da imagem local ainda deverá ser incorporada com o inventário original.

## P1 a P6 — ordem de execução e evidência

O script [run_all_experiments.sh](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/scripts/run_all_experiments.sh) executa o painel controlado combinado, TPE, Random, depois **P5 antes de P4**, e por fim os dois verificadores. As fases são listadas abaixo por ordem de execução do script, não por ordem numérica. O script bloqueia a repetição se encontrar o marcador de início; preservar resultados antes de uma nova execução. **Não executar estes comandos novamente na campanha em andamento.**

```bash
CONTROL_IMAGE_ID="$(docker image inspect --format '{{.Id}}' f1macro-v17-control:review)"
export F1MACRO_CONTROL_IMAGE_ID="$CONTROL_IMAGE_ID"

docker compose run --rm -e F1MACRO_CONTROL_IMAGE_ID control src/run_controlled_panel.py
docker compose run --rm -e F1MACRO_CONTROL_IMAGE_ID control src/campaign_v17_joint.py --optimizer tpe --out-dir results/P3_TPE
docker compose run --rm -e F1MACRO_CONTROL_IMAGE_ID control src/campaign_v17_joint.py --optimizer random --out-dir results/P3_Random
docker compose run --rm -e F1MACRO_CONTROL_IMAGE_ID control src/run_temporal_panel.py
python src/run_automl_panel.py
python src/verify_v17_results.py
python src/summarize_v17.py
```

| Fase | Finalidade | Evidência local disponível em 22/12 |
|---|---|---|
| [P1](../resultados/P1/README.md) | Controles sem reamostragem e sem peso de classe | 18/18 avaliações |
| [P2](../resultados/P2/README.md) | Ablar sampler e peso com parâmetros fixos | 120/168 scores; 48 timeouts |
| [P3 TPE](../resultados/P3_TPE/README.md) | Otimização conjunta orientada por resultados | 180/180 trials, 6/6 folds |
| [P3 Random](../resultados/P3_Random/README.md) | Comparação com busca aleatória, mesmo orçamento | Parcial: 102/180 trials e 3/6 folds às 18h04 BRT |
| [P5 temporal](../resultados/P5/README.md) | Robustez em janelas cronológicas | Pendente |
| [P4 AutoML](../resultados/P4/README.md) | Produtos completos sob orçamento igual | Pendente |
| P6 integração | Verificar e consolidar toda a campanha | Pendente; não há verificação global da reprodução concluída |

### Métricas e interpretação

F1 por classe = média harmônica da precisão e do recall. F1-macro é a média não ponderada dos F1 de cada classe (fraude e legítima), o que dá importância equivalente à classe rara. F1 ponderado atribui peso proporcional ao suporte; AP (average precision) resume a curva precisão-recall; ROC-AUC mede ordenação dos scores. O F1-macro principal usa limiar selecionado na CV interna e congelado; o secundário usa 0,5; AP e ROC-AUC não dependem de um único limiar. Reportar ainda matriz de confusão, F1 da fraude, tempo e falhas. Os seis folds têm sobreposição: média e DP são descritivos, não inferência confirmatória. A base histórica não fornece teste externo independente jamais visto. Escores de P1/P2 por fold original não foram disponibilizados nos anexos, enquanto P3 TPE tem alguns valores publicados arredondados. Manter ND onde não existe evidência, sem imputação.

### Entregáveis e condições para o encerramento

1. Preservar manifestos de dados, splits, imagem, compromisso e logs de execução (incluir no GitHub apenas resumo e hashes, nunca credenciais).
2. Finalizar P3_Random e preservar os arquivos completos; verificar comparação pareada com TPE.
3. Executar P5 e P4 conforme o script original sem alterar orçamentos; relatar falhas sem scores substitutos.
4. Rodar `verify_v17_results.py` e `summarize_v17.py`; registrar saídas e checksums. O PASS original publicado não é o PASS da reprodução local.
5. Exportar notebooks, configuração, código efetivamente executado (respeitada a licença) e inventário de dependências; manter uma separação entre reprodução integral e adaptação.

## Fontes

- [README original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/README.md), [metodologia original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/METHODOLOGY_v1_7.md), [script de execução](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/scripts/run_all_experiments.sh), [relatório de conclusão do benchmark](https://github.com/zz4fap/automl-credit-card-fraud-benchmark/blob/99f1f5bc557622489f230cbc7085106df0e23201/docs/RESULTS_v1_7.md).
- [Manifesto dos anexos recebidos em 22/12](../resultados/manifesto_anexos_2026-12-22.json) e arquivos de comparação por fase.
- [Diário de 21/12](../diario/2026-12-21.md) e [diário de 22/12](../diario/2026-12-22.md), consolidados a partir do histórico da pesquisa e registros fornecidos. Quando a evidência histórica é incompleta, é mantido o estado pendente.
