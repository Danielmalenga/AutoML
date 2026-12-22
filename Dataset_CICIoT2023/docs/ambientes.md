# Ambientes experimentais

| Ambiente | Finalidade | Estado em 22/12/2026 |
|---|---|---|
| Notebook 1 (Colab) | Reprodução original do Credit Card Fraud | Instalação Python e dependências, preparação e divisões originais verificadas; runtime local planejado |
| Notebook 2 (Colab) | Adaptação ao CICIoT2023 | Base recuperada; matriz validada no Drive e WSL2; runtime local planejado |
| WSL2 Ubuntu-AutoML (Docker) | Campanha original atualmente em execução | P3_Random ativo |

O ambiente WSL2 informado possui 8 CPUs e 15 GiB de RAM. O container de controle usa limite de 2 CPUs e 8 GiB. Os notebooks locais deverão ter diretórios e servidores Jupyter distintos (portas propostas 8891 e 8892), mas compartilharão hardware e Docker Engine. Não executar treinamentos concorrentes para comparar tempos, ou sem dimensionar recursos. Não reiniciar o Docker ou WSL2 durante a campanha.

No Colab hospedado, identificou-se ausência de Docker Client, Engine, socket e permissão de escrita nos cgroups. A proposta de conexão local usa Jupyter no WSL2; não expor Docker socket ou servidor sem autenticação. A conexão ainda não foi confirmada.

Referências:
- [Colab: ambientes de execução locais](https://research.google.com/colaboratory/intl/pt-BR/local-runtimes.html)
- [GitHub: benchmark original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark)

## Histórico de instalação e política de dados (21–22/12/2026)

No Colab hospedado, a incompatibilidade Python 3.13.18 vs. exigência 3.10 foi resolvida com Python 3.10.22 e venv separado; a falta de Docker Engine permaneceu. A campanha original usa o Docker no WSL2; os notebooks do Colab, após conexão a Jupyter local, enviarão computação para o WSL2 e não para o runtime hospedado. A conexão e separação efetiva ainda não foram confirmadas. O acesso ao GitHub foi autorizado e a documentação publicada; a base permanece no Drive e WSL2 (SHA-256 da matriz local confirmado no diário), sem versionar o NPY. Ver [roteiro](reproducao_v1_7.md) e [adaptação](adaptacao_ciciot2023.md).

## Validação prévia dos servidores Jupyter locais (22/12/2026)

Conforme saídas do terminal fornecidas pelo pesquisador, o WSL2 tinha 8 CPUs, 15 GiB de RAM total e 14 GiB disponíveis na verificação. O container da campanha original estava ativo havia 12 horas; as portas 8891 e 8892 não apareciam em escuta. Os dois diretórios experimentais e um venv exclusivo para Jupyter já existiam.

| Componente | Versão validada |
|---|---|
| Python | 3.10.12 |
| Jupyter Notebook | 7.6.6 |
| Jupyter Server | 2.21.3 |
| JupyterLab | 4.6.7 |
| IPython | 8.39.0 |
| ipykernel | 7.3.0 |
| jupyter_client | 8.10.0 |
| jupyter_core | 5.9.1 |
| nbclient | 0.11.0 |
| nbconvert | 7.17.2 |
| nbformat | 5.11.1 |
| traitlets | 5.16.1 |

`python -m pip check`: `No broken requirements found.` A resolução de Python e Jupyter apontou para os executáveis do venv dedicado. Isso confirma a disponibilidade das ferramentas, não o funcionamento da conexão Colab. Como Notebook 7 usa Jupyter Server, a próxima etapa utilizará opções `ServerApp`, escuta somente em loopback, origem Colab explicitamente autorizada, autenticação preservada e portas 8891 (Credit Card Fraud) e 8892 (CICIoT2023). Não publicar URLs contendo tokens. Nenhum novo treinamento foi iniciado nesta etapa.

## Arquitetura planejada: Colab, Jupyter local e Docker

![Arquitetura planejada: duas máquinas Colab conectadas às portas 8891 e 8892 no WSL2, com Docker Engine e recursos compartilhados; campanha original preservada.](arquitetura_colab_wsl2_docker.webp)

*Figura fornecida pelo pesquisador em 22/12/2026. Representa a arquitetura proposta; não comprova por si só que as conexões foram estabelecidas.*
