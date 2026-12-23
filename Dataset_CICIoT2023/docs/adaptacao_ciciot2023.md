# Adaptação do protocolo v1.7 ao CICIoT2023

**Estado em 22/12/2026:** dados preparados e recuperados; cópia no Google Drive validada e cópia da matriz no WSL2 confirmada por SHA-256 (`OK`), conforme atualização do diário. Protocolo de adaptação e treinamentos pendentes. Não reutilizar as métricas de fraude como métricas de detecção industrial.

## P0-CIC — construção da base fixa

| Etapa | Registros |
|---|---:|
| Fonte: 309 CSVs e 39 atributos preditores | 46.776.700 |
| Após exclusão de 1.040 inválidos | 46.775.660 |
| Após exclusão de 25.719.648 duplicatas extras | 21.056.012 |
| Após excluir 1.810 registros de 905 pares conflitantes | 21.054.202 |

Pares conflitantes possuem os mesmos preditores e classes binárias divergentes. Foram excluídos os dois integrantes de cada par. Após substituição do runtime Colab, reconstruíram-se as 256 partições limpas na ordem de `_row_id` e reaplicou-se a exclusão de conflitos. O hash da base reconstruída conferiu com o da anterior. [Manifesto de referência](../dados/manifesto_referencia.json).

| Classe | Rótulo | Registros | Proporção |
|---|---|---:|---:|
| 0 | Benign | 1.092.971 | 5,1912% |
| 1 | Malicious | 19.961.231 | 94,8088% |

A classe minoritária é **Benign**, não Malicious; não transferir a semântica da classe fraude = 1 para F1 da classe minoritária. A razão minoria/maioria é cerca de 0,054755. Reamostragem deve operar exclusivamente sobre o treino de cada divisão, com proporções válidas; o intervalo inferior 0,03 da busca original não pode ser copiado cegamente.

## Armazenamento e integridade

Política acordada em 22/12: Google Drive como armazenamento persistente da base de 6,31 GiB; WSL2 como cópia local para execução. GitHub guarda metadados, hashes, código, notebooks, documentação e resultados resumidos, sem enviar o NPY, PCAPs, Parquets, modelos grandes ou credenciais. A presença dos arquivos no WSL2 foi constatada por listagem; o registro mais recente do diário confirma a saída `CICIoT2023_binario_limpo.npy: OK`. O manifesto de recuperação também está presente, mas seu hash não foi verificado nesta etapa.

Verificar, no diretório que contém a base local:

```bash
echo "911d394eefddd452b87482f9dd5cfc0e933d422759ab8ea42e875dd89ed1c323  CICIoT2023_binario_limpo.npy" | sha256sum -c
```

A saída `CICIoT2023_binario_limpo.npy: OK` foi registrada; o comando pode ser repetido para revalidar em futuras transferências. O hash é da base recebida e não da representação em Parquet, CSV ou outra ordenação.

## Adaptação experimental — etapas propostas, ainda não executadas neste protocolo

| Fase | Aplicação ao CICIoT2023 | Gate de evidência |
|---|---|---|
| P0 | Fixar IDs, rótulos, 39 atributos, hashes e protocolo; confirmar integridade | Manifesto, auditoria e splits congelados |
| P1 | Controles Dummy, LR e LightGBM no cenário binário | Sanity check, suporte por classe e escores externos |
| P2 | Comparar samplers e peso de classe, sem reamostrar avaliação | Auditoria fold-local; viabilidade computacional |
| P3 TPE / Random | Comparar otimizadores com objetivo e orçamento idênticos | Espaço de busca válido, seeds e folds comuns; logs separados |
| P4 | Painel de ferramentas AutoML | Confirmar suporte e recursos, reportar falhas |
| P5 | Robustez temporal, somente com cronologia confiável | Timestamps/ordem de captura verificáveis; auditoria temporal |
| P6 | Integrar resultados e limitações | Verificação dos artefatos, resumo e versão do protocolo |

O benchmark usa nested CV repetida 3 × 2 interna/externa sobre o pool reunido. O pipeline anterior da dissertação mencionava 80% treino com CV=3 e 20% teste independente. São desenhos diferentes: a adaptação deverá escolher e congelar explicitamente o desenho antes do treino; não aplicar os dois como se fossem equivalentes. Eventual divisão por grupos de captura pode reduzir leakage entre registros derivados da mesma captura e exige IDs de proveniência. Não alterar a base para implementar essa divisão.

## Viabilidade e próximos passos

- A matriz de preditores float64 sem cópias ocupa cerca de 6,12 GiB; a memória de treino, pré-processamento, vizinhos, amostragem e refit pode exceder 8 GiB. Avaliar recursos e testar com subconjunto de diagnóstico identificado, sem apresentar smoke test como resultado final.
- Conexões dos dois notebooks locais confirmadas; CPU, memória, venv e Docker Engine são compartilhados. Não comprometer a campanha de referência que já está em execução.
- Preservar a verificação do hash local (já aprovada), exportar os notebooks e inventário, definir licença/proveniência, congelar splits e orçamento, pré-registrar alteração em relação à referência e só então treinar.
- Guardar separado `Credit Card Fraud / reprodução original` e `CICIoT2023 / adaptação` em futuros resultados. Para o cenário binário, reportar F1 de Benign e Malicious, Macro-F1 e demais métricas com semântica explícita; cenários 8 e 34 classes são extensão posterior, não resultado desta campanha.

## Etapa 9.1 — inventário e inspeção do código de referência (22/12/2026)

A célula de verificação executada no notebook CICIoT2023 confirmou a existência do repositório local, HEAD `99f1f5bc557622489f230cbc7085106df0e23201`, 19 scripts Python em `src/` e a presença da matriz definitiva de 6,31 GiB. A inspeção subsequente consultou os arquivos versionados do mesmo commit no GitHub; não alterou o checkout em execução.

| Elemento | Comportamento original verificado | Adaptação a estudar |
|---|---|---|
| `campaign_v17_joint.py` (`load_all`, linhas 29–38) | Reúne CSVs de treino/validação e indexa por `_row_id` | Ler NPY estruturado preservando IDs, 39 atributos e classes; excluir metadados dos preditores |
| `freeze_splits.py` e `audit_splits.py` | Congelam/auditam splits e janelas dependentes de `Time` | Separar validação aninhada estratificada da P5; não inventar timestamps |
| `campaign_v17_joint.py` (`suggest`, linhas 40–61) | `sampling_strategy` de 0,03 a 0,30; P2 fixo 0,10 | Limite inferior inválido para parte da busca quando razão minoria/maioria ≈ 0,05475; congelar espaço comum para TPE/Random antes do treino |
| Métricas dos painéis | F1 da minoria codifica `pos_label=1` na referência; AP e probabilidades referem-se a classe 1 | Manter classe 1 Malicious e classe 0 Benign; métricas por classe explicitadas; minoria = Benign |
| `fit_predict`, previsão OOF e `run_automl_panel.py` | Fatias/cópias de DataFrame, padronização, reamostragem e materialização de resultados; painel AutoML grava CSV por execução | Avaliar memória e I/O; escrever evidências em lotes, testar equivalência antes do protocolo final |
| `config/protocol.json`, `protocol_lock.py`, verificadores | Protocolo e compromisso vinculados à base original | Novo compromisso e verificações para CICIoT2023, sem sobrescrever a referência |

A semente original é 20261117, com CV externa e interna 3 × 2, 30 trials por fold externo por otimizador, objetivo Macro-F1 e limiar de 0,05 a 0,95 em passos de 0,01. O limite original é 2 CPUs e 8 GiB por container. Só a matriz numérica float64 ocupa ~6,12 GiB; cópias e modelos podem ultrapassar o limite. P3 mantém listas de dicionários de previsões externas acumuladas (duas previsões por registro, ~42,1 milhões ao final), exigindo atenção especial à materialização. Não foi tomada decisão de reduzir dados, precisão, folds ou orçamento. A próxima etapa é verificar cabeçalho/estrutura do NPY sem carregar os dados e planejar uma cópia separada do código.

## Etapa 9.2 — estrutura NPY confirmada (22/12/2026)

A leitura somente do cabeçalho no Colab conectado ao WSL2 retornou NPY 1.0, shape `(21054202,)`, `fortran_order=False` e dtype estruturado conforme tabela.

| Campo | Tipo | Papel |
|---|---|---|
| `_row_id` | `<i8` (int64) | Identidade da observação, excluída dos preditores |
| `Class` | `\|u1` (uint8) | Alvo binário (0 Benign, 1 Malicious) |
| `classe_original` | `\|u1` (uint8) | Metadado de classe original; não usar como preditor |
| `atributos` | `<f8`, shape `(39,)` | Vetor de 39 preditores float64 |

Arquivo: 6.779.453.236 bytes (6,31 GiB arredondados); 322 bytes/registro × 21.054.202 = 6.779.453.044 bytes de dados, diferença de 192 bytes compatível com cabeçalho NPY e padding. A matriz de atributos isolada ocupa 6,117775 GiB. Volume de armazenamento WSL2: 1.006,85 GiB totais, 903,34 GiB disponíveis no instante observado. A inspeção confirma estrutura e tamanho; não reconta classes nem revalida todo o conteúdo, já identificado pelo SHA-256 da matriz. Nenhum treinamento foi iniciado.

Próxima etapa: criar um clone local independente fixado ao commit de referência, sem copiar arquivos não rastreados da campanha e sem alterar o checkout em execução. O destino proposto será `Maquina_2_CICIoT2023/benchmark_ciciot2023`, com branch local `adaptacao-ciciot2023-v17`. A troca do carregador e os testes de memória ficam para etapas posteriores.

## Etapa 9.3 — clone independente criado (22/12/2026)

Saída apresentada pelo pesquisador confirma o clone local em `Maquina_2_CICIoT2023/benchmark_ciciot2023`, branch `adaptacao-ciciot2023-v17`, HEAD `99f1f5bc557622489f230cbc7085106df0e23201`, 19 scripts Python e `git status --short` sem saída. O clone utilizou `--no-local --no-checkout` e o branch foi criado a partir do commit fixado; o remote foi orientado para a origem pública. Até esta etapa, não foram realizadas alterações no código da cópia nem iniciados novos treinamentos. A matriz permanece fora do clone.

Próximo passo: módulo auxiliar de carregamento NPY em modo somente leitura (`mmap_mode='r'`, `allow_pickle=False`), com validação de shape, dtype e limites de leitura, sem montar um DataFrame integral e sem expor os campos de rótulo como preditores. O teste amostral de I/O é diagnóstico, não treinamento ou substituição da auditoria integral. A integração com `load_all` e o protocolo ainda não está implementada.

## Etapa 9.4.1–9.4.2 — carregador NPY e teste amostral

Módulo auxiliar `src/ciciot2023_data.py` criado na cópia de adaptação. O código fornecido para a célula de criação foi versionado em [scripts/ciciot2023_data.py](../scripts/ciciot2023_data.py) (blob Git `90b8ccdcafd380e3ec522961693804b438cbc1f8`); a identidade do arquivo local com o publicado foi posteriormente conferida pelo hash Git (etapa 9.4.3).

| Saída diagnóstica | Resultado observado |
|---|---|
| X | (21054202, 39), float64 |
| y | (21054202,), uint8 |
| IDs | (21054202,), int64 |
| Flags de escrita X, y e IDs | False para os três |
| Teste de finitude, rótulos em {0,1} e IDs crescentes nos primeiros e últimos 1.000 registros | PASS |
| Código de saída do subprocesso | 0 |

O carregador usa `np.load(..., mmap_mode='r', allow_pickle=False)`; a matriz completa não é materializada por esse carregador. O teste foi executado no Python do venv original como fallback de leitura, sem instalar dependências, e excluiu `Class`, `classe_original` e `_row_id` dos preditores. A leitura amostral não prova finitude/ordenação global nem viabilidade de treino; esses pontos dependem da auditoria anterior e de testes posteriores. O carregador não substitui a verificação SHA-256. Os scripts originais ainda não foram integrados/modificados. Próxima etapa: verificar contrato Pandas/ordem de atributos com lote pequeno e, antes de incorporar o carregador integral aos painéis, planejar uso de memória e divisão de dados.

## Etapa 9.4.3 — identidade do código e metadados

A consulta `git hash-object` retornou `90b8ccdcafd380e3ec522961693804b438cbc1f8`, igual ao blob do carregador publicado (PASS). O estado Git da cópia apresentou exclusivamente `?? src/ciciot2023_data.py`; os scripts rastreados permanecem sem alterações. A saída do manifesto local confirmou 21.054.202 registros, 39 atributos preditores em ordem explícita, Benign = 1.092.971 e Malicious = 19.961.231, hash da matriz e 905 pares conflitantes removidos. A transcrição do JSON exibido na célula foi preservada em [dados/manifesto_base_final_recuperada.json](../dados/manifesto_base_final_recuperada.json). Essa transcrição preserva os metadados, não comprova identidade byte a byte com o arquivo de manifesto local. O SHA-256 citado é da matriz, não do JSON; os hashes do relatório de conflitos e manifesto de origem foram transcritos, sem revalidação dos respectivos arquivos nesta etapa.

Próximo passo: teste de compatibilidade do contrato NumPy → Pandas (DataFrame X, Series y, índice `_row_id`) em lote pequeno e com os nomes dos atributos na ordem do manifesto. Nenhum treinamento nem modificação dos scripts originais.

## Etapa 9.4.4 — compatibilidade NumPy/Pandas confirmada

Teste diagnóstico realizado sobre os primeiros e últimos 1.000 registros usando NumPy 1.26.4 e Pandas 2.1.4 no intérprete existente de referência, em processo separado sem instalação de dependências. X resultou em DataFrame `(2000, 39)` e y em Series `(2000,)`; os 39 nomes foram exibidos na ordem do manifesto. Preservação de atributos, rótulos e IDs, índice único/alinhado e ausência de `_row_id`, `Class` e `classe_original` entre os preditores: PASS; código de saída 0. O teste não materializou a base integral, não treinou modelos e não constitui subamostragem experimental definitiva. O carregador do benchmark ainda não foi substituído.

## Etapa 9.5 — decisões metodológicas a confirmar

- A classe positiva para detecção continua Malicious=1; a classe minoritária é Benign=0. Reportar F1 de ambas, Macro-F1 como objetivo, Weighted-F1 e métricas binárias de precisão/recall/AP/ROC-AUC com classe positiva explícita. As ocorrências de `pos_label=1`, `fraud` e `minority` devem ser auditadas antes de alterar scripts/verificadores.
- A razão global minoria/maioria é 1.092.971/19.961.231 = 0,0547546892 (5,47547%). P2 mantém proposta de proporção 0,10; em P3 propõe-se alterar o intervalo de busca log de [0,03; 0,30] para [0,06; 0,30], igual para TPE e Random. Essa mudança é proposta, não aprovada/congelada. Confirmar validade com contagens dos folds de treino antes do compromisso experimental; a razão válida não garante que ADASYN/SMOTE ou operações de limpeza tenham sucesso sob todos os dados e limites computacionais.
- Manter os 21.054.202 registros na base final; não reduzir precisão, folds, trials ou dataset sem decisão expressa e registro. Nenhum treino novo foi realizado.

## Etapa 9.5.1 — auditoria de métricas e reamostragem

`git grep -n -E` no clone de adaptação confirmou os seguintes pontos do commit original (saída fornecida pelo pesquisador):

| Arquivo/linhas | Achado | Ajuste proposto |
|---|---|---|
| `campaign_v17_joint.py:43` | `suggest_float('sampling_strategy',.03,.30,log=True)` | Alterar para [0,06; 0,30], sujeito à aprovação e auditoria dos folds |
| `campaign_v17_joint.py:64–70` | Seis samplers com razão float | Preservar métodos e parâmetros; validar razão no treino |
| `campaign_v17_joint.py:168–169` | `outer_f1_minority` e limiar fixo usam `pos_label=1` | Minoria Benign passa a `pos_label=0`; reportar também F1 Malicious e Benign |
| `freeze_splits.py:53–75`, `audit_splits.py:13–51` | Somatórios de classe 1 identificados como fraudes | Registrar contagens Malicious e Benign, manter auditoria por ID; separar P5 |
| `run_controlled_panel.py:48,77–78,104` | Contagem reamostrada e F1 da classe 1 rotulados fraude; P2 razão 0,10 | Corrigir semântica dos campos; manter razão fixa e reportar minoria 0 |
| `run_automl_panel.py:85–86`, `run_temporal_panel.py:45–46,49` | F1/contagens da classe 1 rotulados fraude | Reportar classe Malicious=1 e Benign=0, preservar API de probabilidades positiva 1; P5 depende de cronologia real |
| `render_article_results.py:22,30,41`, `summarize_v17.py:22` | F1 da minoria exibido como F1 da fraude | Separar F1 benign/malicious; corrigir resumo, renderização e verificadores associados |
| `config/protocol.json:17,21–22,116` | Métricas específicas de fraude e razão P2 0,10 | Novo protocolo documentará codificação e nomenclatura; preservar valor fixo |

Não substituir globalmente `pos_label=1` por 0: classe positiva Malicious=1 e minoritária Benign=0 são conceitos distintos. O objetivo Macro-F1 não muda. As correções propostas devem ser aplicadas somente à cópia da Máquina 2, com atualização coerente dos produtores, consumidores e verificadores dos resultados. A alteração do intervalo de busca P3 aguarda confirmação do pesquisador; nenhum código de campanha foi modificado neste passo.

## Etapa 9.5.2 — intervalo P3 aprovado (22/12/2026)

O pesquisador confirmou explicitamente a mudança do limite inferior de 0,03 para 0,06. A base fixa possui 1.092.971 Benign (classe 0) e 19.961.231 Malicious (classe 1), com razão minoria/maioria 0,054754689227332724. O intervalo logarítmico [0,06; 0,30] é comum aos dois otimizadores porque ambos chamam a função `suggest()` de `src/campaign_v17_joint.py`. O valor P2 continua 0,10. Não se alteram samplers, classificadores, objetivo Macro-F1, semente, limiar, folds ou orçamento de trials.

[Patch 9.5.2](../patches/9.5.2_p3_sampling_strategy.patch) preparado a partir do commit de referência `99f1f5bc557622489f230cbc7085106df0e23201`, alterando exclusivamente a linha da sugestão de `sampling_strategy`. A decisão está aprovada, mas a execução da célula de aplicação e verificação no clone local da Máquina 2 ainda aguarda a saída do pesquisador. O intervalo precisa ser validado com as contagens efetivas de cada partição de treinamento; ele não garante sucesso de cada sampler, especialmente métodos de vizinhança e limpeza.

A adaptação semântica das métricas (minoria Benign=0 versus classe positiva Malicious=1) fica para a próxima subetapa, de modo a alterar produtores, consumidores e verificadores de forma coerente. A base, a campanha original e o compromisso experimental não foram modificados por esta publicação. O protocolo CICIoT2023 não está congelado e nenhum novo treinamento está autorizado nesta etapa.

### Validação local da etapa 9.5.2 — PASS

A saída fornecida pelo pesquisador confirmou as proteções de repositório experimental, commit de referência e branch de adaptação (PASS), aplicação do patch, validação sintática e alteração controlada (PASS). O diff contém apenas a troca de `.03` por `.06` na função `suggest()`; o blob passou de `fd7c6d4` para `9690450` (prefixos). O status local mostra `M src/campaign_v17_joint.py` e `?? src/ciciot2023_data.py`. Nenhum treinamento foi iniciado. A saída foi repetida na mensagem; registra-se uma validação, não duas execuções independentes. Ainda é necessário verificar as proporções nos folds efetivos.

## Etapa 9.5.3 — métricas binárias por classe (patch preparado)

- Objetivo e limiares preservados: Macro-F1, limiar selecionado internamente e limiar fixo 0,5. A probabilidade positiva continua referindo-se a Malicious=1. A minoria Benign=0 não redefine a classe positiva.
- Novo módulo `src/ciciot2023_metrics.py` calcula F1, precisão e recall por classe a partir de matrizes de confusão na ordem [0,1], nos dois limiares. A chave `outer_f1_minority` (e variante de limiar fixo) passa a ser um alias explícito do F1 Benign. Os casos de denominador zero retornam 0, como no código original. O suporte verdadeiro deve conter ambas as classes e ser igual nas duas matrizes.
- Adaptados no patch os produtores de métricas de P1/P2, P3, P4 e P5, os consumidores de resumo e artigo e o verificador integrado de resultados. O verificador compara as métricas registradas às matrizes correspondentes, incluindo Macro-F1. As médias e desvios-padrão por classe são calculados sobre os folds com sucesso; falhas não recebem escores inventados.
- Patch [9.5.3_metricas_binarias.patch](../patches/9.5.3_metricas_binarias.patch), commit `e495cfde1aa7bc721b6f90665a4fe1e98fe9423e`, SHA-256 `ef9562fdf04850a6e905e50a59636602fc3925e4d7310e40b7f8fd8b83e6ff51`. Geração e teste realizados em diretório temporário com as fontes do commit de referência, após simular a alteração 9.5.2: aplicação limpa, sintaxe de todos os oito arquivos, preservação byte a byte do resultado esperado, métricas em matrizes sintéticas (inclusive sem previsões de uma classe), rejeição de metricas ausentes ou trocadas: PASS. Isso não constitui execução do benchmark real nem validação do ambiente WSL2.
- Aplicação na Máquina 2 e teste local aguardam a próxima saída. Contagens de classe ainda nomeadas `fraud`, carregador, protocolo definitivo e manifesto de splits, semântica do relatório histórico/rotas de saída e viabilidade temporal P5 pertencem às próximas etapas; os ajustes de métricas não autorizam P5 sem timestamps. Nenhum treinamento iniciado.

### Validação local da etapa 9.5.3 — PASS

O pesquisador apresentou a saída da célula na Máquina 2: proteção de repositório/commit/branch, SHA-256 do patch, sete arquivos anteriores, compatibilidade, aplicação, sintaxe dos oito arquivos e cinco verificações de métricas: PASS. Teste sintético retornou F1 Benign 0,6666666667, F1 Malicious 0,9545454545, F1 da minoria 0,6666666667 e Macro-F1 0,8106060606; limiar fixo 0,5: respectivos F1 0,7058823529, 0,9726775956 e Macro-F1 0,8392799743. Esses valores não são resultados experimentais do CICIoT2023. Estado reportado: sete scripts rastreados modificados (33 inserções/17 exclusões) e dois módulos auxiliares não rastreados. Nenhum treinamento iniciado. A etapa 9.5.3 usou o estado esperado de 9.5.2 (intervalo P3 [0,06; 0,30]); nenhuma restauração a [0,03; 0,30] foi executada.

## Etapa 9.6 — integração do carregador NPY/Pandas (patch preparado)

- Substituição isolada da função compartilhada `load_all(data_dir)` em `src/campaign_v17_joint.py`. Os painéis e scripts de splits que importam essa função passam a receber X (DataFrame) e y (Series) do NPY, preservando os 39 preditores float64 e IDs int64, sem montagem de CSV ou nova deduplicação. O novo módulo `src/ciciot2023_pandas.py` exige manifesto com ordem exata de atributos, identificação e dimensões/contagens declaradas; o carregador anteriormente validado abre a base com mmap_mode='r'. O retorno mantém os rótulos na representação uint8 do NPY, com valores 0/1 inalterados, em vez de converter integralmente para int64. O módulo exige visualizações que compartilhem memória e não sejam graváveis; não materializa deliberadamente os 6,31 GiB em RAM.
- A localização é configurável por `CICIOT2023_DATA_DIR`; se ausente, usa o argumento data_dir e exige os dois arquivos NPY/manifesto, sem fallback silencioso para Credit Card Fraud. O diretório local da base fica fora do clone. A montagem Docker somente leitura e a propagação dessa variável serão configuradas antes dos treinamentos, com tags de imagem separadas da reprodução original.
- [Patch 9.6_carregamento_npy_pandas.patch](../patches/9.6_carregamento_npy_pandas.patch), commit `2238e2447fd514d6a79c99c8e347a04b335f78de`, SHA-256 `13172b5417d6d70cc29e9f0517c14cd4c5ecea2fa152d53de75e2a74c58fcea5`. Testado fora do WSL2 com matriz sintética estruturada de 12 registros e IDs não consecutivos, NumPy 2.3.5/Pandas 2.2.3, preservação de valores/ordem/IDs, visualizações read-only, variável de ambiente, rejeição de manifesto com ordem incorreta, sintaxe e aplicação byte a byte: PASS. O teste usou constantes de quantidade/tamanho ajustadas apenas em memória para a fixture. Validação local com NumPy/Pandas do projeto e base integral ainda pendente.
- O SHA-256 presente no manifesto é conferido como identidade declarada, não recalculado pela função. A abertura integral não demonstra viabilidade de treinamento: fatias por índice, escalonamento, samplers, modelos e saídas OOF podem materializar múltiplas cópias. Próximo teste local: dimensões integrais e leitura amostral das extremidades, sem percorrer todos os registros, em subprocesso limitado e sem treinar modelo. Auditorias globais e adaptação dos folds, inclusive P5, permanecem pendentes.

### Validação local da etapa 9.6 — PASS

O pesquisador apresentou a saída do WSL2: proteção do ambiente, identificação do carregador, SHA-256 do patch, aplicação e verificação dos arquivos: PASS. A função integrada retornou X de dimensão (21.054.202, 39), y de dimensão (21.054.202,), preditores float64, rótulos uint8, índice compartilhado e visualizações protegidas contra escrita. Exclusão de metadados e comparação dos atributos, rótulos e IDs nos cinco registros iniciais e finais: PASS. Pico de RAM informado pelo subprocesso de diagnóstico: **144,31 MiB** (RSS máximo Linux, não memória virtual nem pico de treinamento). O NPY não foi percorrido integralmente nem teve seu SHA-256 recalculado nesta etapa. Estado reportado: sete scripts rastreados modificados, três módulos auxiliares não rastreados. Nenhum treinamento iniciado.

## Etapa 9.7.1 — diagnóstico da divisão aninhada (preparado)

- Os scripts originais `freeze_splits.py` e `audit_splits.py` foram revisitados: ambos materializam fatias de atributos, calculam hashes de IDs com listas Python e exigem janelas temporais por `Time`. A base CICIoT2023 não possui esse atributo; IAT é intervalo entre eventos, não cronologia absoluta. P5 fica bloqueado enquanto não houver timestamps/proveniência verificáveis ou decisão explícita de não execução. Não será inventada uma ordem temporal pelo ID.
- Pretende-se preservar nested CV estratificada 3×2 externo/3×2 interno, semente 20261117 e semente interna + índice externo, sem divisão 80/20 adicional. Para a fixação/auditoria, planeja-se construir as partições apenas com rótulos e marcador de comprimento, sem materializar os 39 atributos, com hash SHA-256 de IDs int64 little-endian ordenados equivalente à implementação da referência.
- Limites conservadores derivados somente das contagens declaradas: razão minoria/maioria máxima no treino externo 0,054754740695970625 e interno 0,05475481584163862; ambos abaixo de 0,06. É uma verificação teórica de suporte, não validação de um sampler nem dos folds reais.
- [Script 9.7.1_diagnostico_folds.py](../scripts/9.7.1_diagnostico_folds.py), commit `fbeebfee56b1592e24621d9331b324354b69c4a9`, SHA-256 `1d818f40b77f3920a5a2c1c5ee0a23753b48b3fe59e5dec7aba1b8160561dcdc`. Testado em ambiente temporário com scikit-learn 1.8.0 e 600 registros fictícios: equivalência exata dos seis splits externos e 36 internos com matriz de atributos versus marcador, hash equivalente, cobertura por repetição e ausência de sobreposição: PASS. A versão do WSL2 deverá ser verificada no teste local. Nenhum fold real fixado, nenhuma leitura integral de dados ou treinamento. Antes de executar a fixação real, será feito diagnóstico contemporâneo de recursos e containers, para não interferir com a reprodução original.

### Validação local da etapa 9.7.1 — PASS

O pesquisador informou retorno 0 na execução do diagnóstico no WSL2, scikit-learn 1.3.2 (igual à referência), semente 20261117, 6 folds externos, 36 internos e 30 trials por fold externo. Equivalência dos índices entre matriz de atributos e marcador em dados sintéticos, hashes de IDs e cobertura por repetição: PASS. Verificação teórica de suporte: treino externo razão máxima 0,054754740695970625, interno 0,05475481584163862, abaixo dos limites 0,06 (P3) e 0,10 (P2). P5 continua bloqueado por ausência de Time; não há decisão de exclusão definitiva.

Diagnóstico de recursos simultâneo: WSL2 com 8 processadores, RAM total 15 GiB, disponível 13 GiB, swap 4 GiB sem uso; disco 1.007 GiB total, 904 GiB disponíveis. Container da referência estava ativo havia 14 horas, CPU 202,22%, RAM 663,3 MiB de 8 GiB (8,10%). A medição é instantânea e não permite inferir término, fase exata, pico ou disponibilidade garantida durante outro trabalho. Não foram gerados os folds reais nem iniciados treinamentos.

**Esclarecimento metodológico:** trata-se de extensão/adaptação do v1.7 a outro dataset, não de reprodução numérica idêntica. Pretende-se preservar a validação aninhada, semente, orçamento de trials, objetivo, modelos e samplers. As mudanças comprovadas até aqui são carregador/formato, semântica de métricas por classe, limite inferior P3 e implementação diagnóstica mais econômica de splits. A validação temporal e a viabilidade do envelope de recursos original continuam pendentes. O protocolo e os folds ainda não foram congelados; resultados sintéticos não constituem evidência experimental do CICIoT2023.

## Etapa 9.7.2 — preparação da fixação estratificada (módulo auxiliar)

- [Código publicado](../scripts/9.7.2_fixacao_folds.py), commit `9203f39a50f28a507ea9480b7ffc518c146cb3d4`, SHA-256 `688f68f8fc93f4dea3cc23a42928facab2f4f254aca7be5cadfe7f4347686df2`. Módulo destinado à cópia independente, como `src/ciciot2023_splits.py`. Nenhum script original ou manifesto de referência é substituído nesta etapa.
- Modos separados: self-test, freeze e audit. Leitura sequencial do NPY em blocos, SHA-256 integral, validação de cabeçalho, ordem/uniqueness dos IDs, rótulos binários e contagens; conserva somente IDs e rótulos na RAM. Preserva RepeatedStratifiedKFold 3×2/3×2, sementes originais, ordem dos registros, SHA-256 dos IDs ordenados int64 little-endian e checagens de cobertura, disjunção, suporte e razão de treino. Não cria holdout adicional, não subamostra nem treina.
- Testes executados em ambiente temporário (NumPy 2.3.5, scikit-learn 1.8.0): NPY sintético, rejeição de digest incorreto e partição sobreposta, equivalência de hashes e contagens dos 6 externos/36 internos com a referência usando os 39 atributos: PASS. Teste local na versão fixada 1.3.2 ainda pendente. O diagnóstico do usuário mostrou container original ativo; por cautela apenas instalação e teste sintético serão realizados agora. A fixação real exige autorização/condições apropriadas de recursos e utilitário na versão NumPy 1.26.4/scikit-learn 1.3.2.
- O modo freeze posteriormente criará exclusivamente `config/split_manifest_ciciot2023.json` (não sobrescreve manifesto anterior); audit reconstruirá e comparará todo o conteúdo. P5 continua explicitamente bloqueado, não eliminado. O manifesto ainda não é compromisso experimental, e o módulo ainda não está ligado a `freeze_splits.py`, `audit_splits.py` ou às rotinas de treino/verificação. Essa integração e a viabilidade do orçamento de RAM original exigem etapas subsequentes.

### Validação local da etapa 9.7.2 — PASS

O pesquisador apresentou saída do notebook conectado ao WSL2: proteção do repositório/commit/branch, SHA-256 do módulo e sintaxe, extração de IDs/rótulos do NPY sintético e rejeição de hash incorreto, equivalência de hashes e contagens dos seis folds externos e 36 internos, cobertura/disjunção/suporte das classes e instalação: PASS. `src/ciciot2023_splits.py` aparece como novo módulo no clone independente, junto aos três auxiliares anteriores; os sete scripts rastreados permanecem modificados conforme etapas anteriores. O teste usou o ambiente virtual de referência (versão scikit-learn 1.3.2 informada em 9.7.1), não reimprimiu as versões nesta saída. Nenhum fold real foi fixado, nem treinamento iniciado.

### Etapa 9.7.3 — procedimento de fixação real proposto

Próxima execução usa o modo `freeze` do mesmo módulo publicado, verifica previamente o SHA-256 do código, branch/commit, ausência de marcadores locais e manifesto preexistente, versões do ambiente e disponibilidade de recursos. O notebook deve interromper antes da leitura integral se detectar containers ativos ou processos da campanha original; o pesquisador também deve confirmar que a campanha original não está agendada/em execução entre fases. Limite conservador de 8 GiB de RAM disponível no início e subprocesso com prioridade reduzida e threads numéricas limitadas a 1 destinam-se apenas à fixação, não alteram o protocolo dos treinamentos. Não garantem ausência absoluta de competição caso outra carga se inicie depois. A base e o manifesto de referência permanecem intactos; o único novo resultado previsto é `config/split_manifest_ciciot2023.json` após verificações. Auditoria por reconstrução (9.7.4), integração com scripts v1.7 e compromisso experimental permanecem pendentes. P5 segue bloqueado.

### Etapa 9.7.3 — aguardando disponibilidade da Máquina 3

A saída fornecida pelo pesquisador confirmou proteção do repositório, commit/branch, integridade do módulo e localização da base: PASS. A checagem Docker identificou container da imagem de referência `f1macro-v17-control:review` em execução havia 15 horas. A fixação real deve permanecer adiada para preservar o treinamento original. A fase específica e o progresso não foram confirmados nessa saída abreviada. Não há evidência de início da leitura integral, criação do manifesto ou treinamento CICIoT2023. Próximo passo: verificar o estado da campanha original e retomar 9.7.3 apenas quando houver disponibilidade.

### Atualização da disponibilidade da Máquina 3

Diagnóstico fornecido em 22/12/2026 às 21h42 BRT: comando do container confirmou `src/campaign_v17_joint.py --optimizer random --out-dir results/P3_Random`. Quatro folds externos concluídos, quinto estudo iniciado e trials 0–10 concluídos, total de 131/180 (72,78% dos trials), faltando 49; ainda não há confirmação de conclusão do quinto fold. CPU 203,98%, memória 664,1 MiB/8 GiB (8,11%). O F1-macro externo do fold 4 apareceu arredondado como 0,92989 e o melhor valor interno observado do quinto fold foi 0,9269135338496224 (trial 7). Horários dos logs diferem do relógio BRT exibido; não se assumiu sincronização/fuso confirmado. A fixação 9.7.3 continua aguardando a conclusão/disponibilidade da campanha original, sem interromper o treinamento.

## Etapa 9.7.4 — procedimento de auditoria preparado

A pedido do pesquisador, prepara-se antecipadamente a célula de auditoria, sem saltar o pré-requisito 9.7.3. O comando `src/ciciot2023_splits.py audit --data-dir <diretório da base> --output config/split_manifest_ciciot2023.json` exige o manifesto real existente, usa o ambiente de referência e reconstrói os 6 folds externos/36 internos com as mesmas sementes e rotina determinística, recalcula o SHA-256 integral da base, os hashes dos IDs e as contagens, verifica disjunção/cobertura/suporte e compara todo o conteúdo reconstruído com o manifesto congelado. É auditoria por reconstrução, não implementação independente do gerador. A célula verificará o SHA do módulo e do manifesto antes/depois, os marcadores de execução, a disponibilidade de RAM e a ausência de cargas Docker/campanhas detectadas. Até a fixação real e a disponibilidade da Máquina 3, apenas preparação: nenhum manifesto real ou auditoria concluída; P5 permanece bloqueado. A integração dos wrappers originais, orçamento computacional (9.8) e compromisso experimental (9.9) continuam pendentes.

## Etapa 9.8.1 — diagnóstico de recursos preparado

Enquanto a Máquina 3 ainda executa a campanha original e as etapas 9.7.3/9.7.4 aguardam o manifesto real, pode-se executar diagnóstico somente de leitura no notebook CICIoT2023: identificar WSL2, arquitetura, processadores lógicos/topologia, afinidade, RAM/swap, disponibilidade de disco, presença/tamanho do NPY e do manifesto, versão do ambiente virtual de referência, versões Docker/Compose e limites/uso dos containers ativos. Não executar builds, instalar bibliotecas, alterar configuração ou ler integralmente a base. A consulta de GPUs é apenas indicativa (dispositivos/utilitário); a política de GPU desativada do protocolo permanece. Estimar apenas o tamanho lógico dos 39 preditores float64 e comparar com o teto original de 8 GiB, sem alegar pico real; fatias, escala, reamostragem, estimadores e OOF exigirão memória adicional. A infraestrutura de treinamento não é aprovada por esse diagnóstico isolado. As medições serão registradas após o pesquisador apresentar a saída; nenhum novo treinamento, alteração orçamentária ou manifesto de folds foi produzido.

### Diretriz metodológica confirmada pelo pesquisador — fidelidade v1.7

O pesquisador confirmou que se devem manter os procedimentos originais. A célula auxiliar 9.8.1 de diagnóstico WSL2 é opcional e não substitui a validação de referência nem constitui nova exigência do protocolo. O fluxo oficial deve conservar a sequência de `scripts/run_all_experiments.sh`, com adaptações mínimas e documentadas no clone independente CICIoT2023. Após fixar e auditar as divisões reais (9.7.3/9.7.4), integrar os pontos de entrada `src/freeze_splits.py`/`src/audit_splits.py` e inventário do compromisso aos novos dados, revisar os parâmetros do protocolo e receitas Docker; efetuar a fixação do compromisso antes dos builds e antes da validação `src/preflight_campaign.py` e dos testes sintéticos `src/probe_tool_images.py`, conforme a ordem da referência. A etapa 9.8 prepara/analisa os recursos e receitas; os testes oficiais de preflight (que verificam o compromisso e as imagens) ficam após 9.9 e antes de qualquer treinamento. Não executar `record_environment.py` v1.6 como etapa oficial da campanha v1.7; o script é legado e utiliza o código/manifesto antigo. O uso de `preflight_campaign.py` não é autorizado antes de a auditoria real e o compromisso adaptado estarem válidos. Não alterar orçamento de trials/tempo, CPUs/RAM, modelos, divisões ou objetivos sem justificativa e aprovação prévias. P5 permanece bloqueado pela ausência de timestamp absoluto verificável; uma eventual não execução e tratamento na suíte de verificação exigem decisão específica. O checkout, os containers e as imagens de referência da Máquina 3 devem permanecer intocados. Nenhum treino, build ou alteração do protocolo experimental realizado nesta atualização documental.

## Etapa 9.8 — conferência dos parâmetros e receitas originais (preparação)

Para manter fidelidade à referência, a célula 9.8.2 será somente de leitura, usando o próprio `config/protocol.json` como referência canônica e comparando-o com `git show HEAD:config/protocol.json`; conferirá `docker-compose.yml`, a configuração resolvida pelo Docker Compose e os limites por serviço, sem construir/iniciar containers ou editar arquivos. As receitas originais definem plataforma linux/amd64, 2 CPUs, 8 GiB, 1024 PIDs, rede none e quatro bibliotecas numéricas com limite de duas threads; os oito serviços AutoML têm versões específicas de Python. O README/Compose prescrevem execução sequencial no mesmo host, e a virtualização WSL2 deve ser documentada ao comparar o tempo. A presença de tags `f1macro-v17-*:review` no clone adaptado sinaliza conflito potencial com a Máquina 3; construção futura usará tags próprias e montagem somente leitura da matriz, sem sobrescrever o original. Nenhum build, ajuste de orçamento ou alteração do protocolo nesta etapa. A ausência de limite global no P3 (30 trials por fold e otimizador) será preservada até eventual justificativa e aprovação. Os valores declarados ainda precisam ser reconciliados com constantes dos scripts executores e a viabilidade da memória integral. O preflight e os probes oficiais exigem compromisso válido e imagens construídas, por isso ficam após 9.9. A fixação e auditoria dos folds reais seguem pendentes; somente preparação não equivale à validação experimental.

### Validação local das etapas 9.8.1 e 9.8.2 — PASS de diagnóstico/conferência

Saídas do pesquisador: Linux WSL2 kernel 6.18.33.2-microsoft-standard-WSL2, x86_64, virtualização Microsoft, Intel Xeon E5-2650L v4 @ 1,70 GHz, oito CPUs lógicas visíveis/disponíveis ao processo (não se presume exclusividade de núcleos físicos). RAM indicada 15 GiB total/13 GiB disponíveis, swap 4 GiB sem uso; disco disponível 903,27 GiB; NPY 6,31 GiB. Python 3.10.12, NumPy 1.26.4, Pandas 2.1.4, scikit-learn 1.3.2, imbalanced-learn 0.12.4, Optuna 4.9.0, LightGBM 4.6.0 e SciPy 1.11.4. Docker 29.10.2, Compose v5.8.1, daemon Linux x86_64 com 8 CPUs. Container original ativo havia 15h, CPU 205,14%, RAM 575,6 MiB/8 GiB (7,03%); medição instantânea, não confirmação de avanço/fim posterior. Política de recursos atual idêntica ao HEAD de referência. Docker Compose byte a byte idêntico, SHA-256 `bef5bf1a45bd8bc53831de09abf67693a1e051d43ff52d51fc32883f004f38f0`; validação `docker compose config --quiet`: PASS. Configuração resolvida dos nove serviços: linux/amd64, 2 CPUs, 8589934592 bytes, 1024 PIDs, rede none; tags originais ainda presentes, não construir sobre elas. Diff rastreado das receitas Docker/requirements vazio. Nenhum build, treino ou alteração. Não constitui validação de compatibilidade das imagens nem viabilidade com base integral. 9.7.3/9.7.4 permanecem pendentes.

### Etapa 9.8.3 — conferência do orçamento implementado (preparação)

Auditar somente por leitura a política de `config/protocol.json` e as expressões relevantes dos scripts originais e adaptados: timers P1/P2 e P5 (900 s), defaults e chamada `study.optimize` de P3 (30 trials, timeout 0 convertido para None), defaults e cálculo dos caps P4 (900 s planejados, 100 s por ajuste interno, reserva/refit de 180 s, tolerância de 15 s e cleanup conforme código). Comparar sintaxe estrutural por AST para não confundir adaptações de métricas com alteração de orçamento. Não acrescentar timeout global ou modificar constantes nesta etapa. P5 permanece bloqueado. A equivalência estática não substitui teste real, auditoria ou compromisso.

### 23/12/2026 — conclusão do P3_Random (Máquina 3) e liberação de recursos

Às 11:04:25 BRT, saída local fornecida pelo pesquisador confirma `results/P3_Random/run_completed.json` com `status: COMPLETED`, `optimizer: random`, 6 folds externos e 180 trials (30 por fold). Tempo decorrido registrado pelo shell: 1252m50.286s (20h52min50.286s). F1-Macro externo no log arredondado: 0,93367; 0,93483; 0,91045; 0,92989; 0,93571; 0,93719; média aproximada 0,93029. LightGBM selecionado nos seis folds; samplers: RandomOverSampler, SMOTETomek, SMOTE, nenhum, RandomOverSampler, RandomOverSampler. Resultados `campaign_summary.json`, `nested_outer_folds.csv`, `nested_outer_fold_details.json`, `nested_oof_predictions.csv`, `sampler_audit_events.jsonl`, marcadores inicial e final presentes. A comparação com a referência em precisão integral permanece pendente da leitura dos arquivos; não confundir o marcador de conclusão com a auditoria científica oficial nem inferir identidade dos resultados. `docker ps -a` não apresenta containers no momento da consulta; host WSL2 8 CPUs, 15 GiB de RAM total/14 GiB disponíveis, 4 GiB swap sem uso, 904 GiB de disco disponível. O bloqueio por container ativo para a fixação dos folds CICIoT2023 desapareceu nessa consulta, mas os pré-requisitos devem ser reconferidos imediatamente antes de executar 9.7.3. 9.7.3/9.7.4, 9.8.3–9.8.5 e o compromisso permanecem pendentes. Nenhum treinamento, build ou ajuste de recursos efetuado nesta atualização documental.

### 23/12/2026 — retomada da Máquina 3 e investigação temporal CICIoT2023

Inventário local fornecido pelo pesquisador confirmou P1/P2 finalizado com 186 avaliações e 48 falhas registradas; P3_TPE e P3_Random concluídos (180 trials cada); P5 e P4 sem marcadores de início. Das nove imagens requeridas (controle e oito AutoML), oito estavam disponíveis; faltava Auto-PyTorch. Diretório `results/preflight/` não localizado nessa consulta, sem inferir se houve probes prévios em outro local. O script original `scripts/run_all_experiments.sh` do commit `99f1f5bc557622489f230cbc7085106df0e23201` ordena P5 antes de P4, seguido por verificação e síntese P6. O pesquisador confirmou manter P5 → P4 → P6, sem mudar código, hiperparâmetros ou orçamentos. A verificação do compromisso falhou inicialmente: inventário comprometido de 69 arquivos versus 85 atuais, 16 checkpoints não comprometidos em `src/.ipynb_checkpoints/`, zero ausentes e zero alterados. Os checkpoints foram arquivados fora do checkout, sem exclusão. Às 19:11 (horário local indicado no nome do backup), resultado local `COMMITMENT_VALID`, 69 arquivos; SHA-256 de protocolo `0150cab0a76feff52fd87385745bff17892b085d26e3427f591dd565c5a493ac`; manifesto `1ad8291b8fde9cb8caeb6981fadee7f5ef57b35821cdf8112c13a29f8894101d`. Não foi recriado o compromisso. A seguir: auditoria real original das divisões, preparação da imagem ausente e gates oficiais, antes de P5/P4. A integridade do compromisso não equivale por si só à auditoria integral das execuções anteriores.

Paralelamente iniciou-se download do PCAP.zip CICIoT2023 na fonte CIC Research (127 GB indicados pelo navegador). Objetivo: investigar a viabilidade de associar timestamps de captura aos registros tabulares e à base definitiva congelada. O IAT não constitui timestamp absoluto; nem IAT nem `_row_id` serão adotados como substitutos sem evidência de cronologia. A recuperação e associação ainda não foram demonstradas; P5 CICIoT2023 permanece bloqueado. Não modificar a base definitiva nem iniciar experimentos cronometrados concorrentes com atividade intensiva de download, extração ou processamento. Nenhuma nova execução científica ou alteração de protocolo nesta atualização.
