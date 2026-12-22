# Resultados — reprodução do Credit Card Fraud v1.7

Atualizado em 22/12/2026 com os três pacotes de comparação disponibilizados pelo pesquisador. **Nenhum destes resultados foi medido no CICIoT2023.** O registro parcial anterior de P3_Random permanece inalterado.

| Fase | Referência original | Reprodução local | Evidência |
|---|---|---|---|
| P1 | 18/18 | 18/18; 3/3 médias compatíveis na precisão publicada | [P1](P1/README.md) |
| P2 | 168/168 | 120/168 scores, 48 timeouts; 19/20 médias válidas compatíveis | [P2](P2/README.md) |
| P3 TPE | 180/180 trials | 180/180, 6 folds; média 0,9316036157883253 | [P3_TPE](P3_TPE/README.md) |
| P3 Random | 180/180 trials | 102/180, 3/6 folds (18h04 BRT) | [P3_Random](P3_Random/README.md), [CSV parcial](p3_random_parcial_2026-12-22.csv) |
| P4 | 22/48 scores, 26 falhas | Pendente | [P4](P4/README.md) |
| P5 | 9/9 | Pendente | [P5](P5/README.md) |

P1 e P2 juntos contabilizam 186 avaliações previstas, 138 métricas disponíveis e 48 indisponíveis. O reaparecimento de dois braços de controle em P2 não é replicação independente. TPE versus Random: aguardar a conclusão de ambos antes de comparar diferenças pareadas. As referências originais são resultados da publicação (novembro de 2026) e não substituem resultados locais.

## Preservação e convenções

- [Manifesto SHA-256 dos anexos de comparação](manifesto_anexos_2026-12-22.json): identifica os três ZIPs recebidos e todos os 13 arquivos extraídos; os conteúdos foram preservados byte a byte, sem converter BOM, delimitadores ou números.
- Arquivo 01 por fase: comparação por fold; 02: agregados; 03: resultados reproduzidos filtrados (P1/P2), ou folds externos originais da execução TPE; 04: JSON de sumário TPE. Os respectivos LEIA_ME esclarecem procedência.
- Campos vazios / ND significam indisponibilidade, ausência de publicação ou falha; nunca zero. Métricas por fold originais P1/P2 indisponíveis. P3 TPE indica comparação com métricas originais arredondadas. Delta = reprodução menos original publicado; compatibilidade de arredondamento não comprova identidade numérica integral.
- Registrar configuração, fold, valor integral, fonte, data, duração, motivo de falha, suporte, condições de execução e versão do protocolo. A base já foi usada em estudos anteriores: os resultados são exploratórios, não confirmação independente.

[Roteiro completo das etapas](../docs/reproducao_v1_7.md) · [Adaptação CICIoT2023](../docs/adaptacao_ciciot2023.md).
