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
- Conectar dois notebooks locais a ambientes distintos, mas lembrar que CPU, memória e Docker Engine são compartilhados. Não comprometer a campanha de referência que já está em execução.
- Preservar a verificação do hash local (já aprovada), exportar os notebooks e inventário, definir licença/proveniência, congelar splits e orçamento, pré-registrar alteração em relação à referência e só então treinar.
- Guardar separado `Credit Card Fraud / reprodução original` e `CICIoT2023 / adaptação` em futuros resultados. Para o cenário binário, reportar F1 de Benign e Malicious, Macro-F1 e demais métricas com semântica explícita; cenários 8 e 34 classes são extensão posterior, não resultado desta campanha.
