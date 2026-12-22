# Ambientes experimentais

| Ambiente | Finalidade | Estado em 22/12/2026 |
|---|---|---|
| Notebook 1 (Colab) | Reprodução original do Credit Card Fraud | Instalação Python e dependências, preparação e divisões originais verificadas; servidor local iniciado; execução via Colab confirmada |
| Notebook 2 (Colab) | Adaptação ao CICIoT2023 | Base recuperada; matriz validada no Drive e WSL2; servidor local iniciado; execução via Colab confirmada |
| WSL2 Ubuntu-AutoML (Docker) | Campanha original atualmente em execução | P3_Random ativo |

O ambiente WSL2 informado possui 8 CPUs e 15 GiB de RAM. O container de controle usa limite de 2 CPUs e 8 GiB. Os dois notebooks locais usam diretórios e servidores Jupyter distintos (portas 8891 e 8892), e compartilham hardware, venv e Docker Engine. Não executar treinamentos concorrentes para comparar tempos, ou sem dimensionar recursos. Não reiniciar o Docker ou WSL2 durante a campanha.

No Colab hospedado, identificou-se ausência de Docker Client, Engine, socket e permissão de escrita nos cgroups. A proposta de conexão local usa Jupyter no WSL2; não expor Docker socket ou servidor sem autenticação. A execução dos dois notebooks via conexão local foi confirmada nas saídas descritas ao final.

Referências:
- [Colab: ambientes de execução locais](https://research.google.com/colaboratory/intl/pt-BR/local-runtimes.html)
- [GitHub: benchmark original](https://github.com/zz4fap/automl-credit-card-fraud-benchmark)

## Histórico de instalação e política de dados (21–22/12/2026)

No Colab hospedado, a incompatibilidade Python 3.13.18 vs. exigência 3.10 foi resolvida com Python 3.10.22 e venv separado; a falta de Docker Engine permaneceu. A campanha original usa o Docker no WSL2; os notebooks do Colab, após conexão a Jupyter local, enviarão computação para o WSL2 e não para o runtime hospedado. A conexão e os diretórios distintos foram posteriormente confirmados nas saídas dos notebooks. Não há isolamento de hardware ou permissões. O acesso ao GitHub foi autorizado e a documentação publicada; a base permanece no Drive e WSL2 (SHA-256 da matriz local confirmado no diário), sem versionar o NPY. Ver [roteiro](reproducao_v1_7.md) e [adaptação](adaptacao_ciciot2023.md).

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

## Inicialização dos servidores (22/12/2026)

As saídas do Jupyter Server 2.21.3 confirmaram a inicialização em loopback nas portas previstas e com diretórios raiz distintos:

| Ambiente | Porta | Horário de inicialização (BRT, conforme log) | Estado |
|---|---:|---|---|
| CICIoT2023 | 8892 | 19:26:11 | Inicialização confirmada |
| Credit Card Fraud | 8891 | 19:34:30 | Inicialização confirmada |

As extensões Notebook, JupyterLab e jupyter_server_terminals foram carregadas. O aviso sobre servidores de linguagem não instalados não impediu a inicialização. A autenticação por token permanece habilitada; credenciais foram omitidas deste registro. A disponibilidade simultânea das duas portas, o acesso pelo navegador Windows e a execução de células via Colab ainda devem ser validados. Nenhum treinamento novo foi confirmado. A campanha original não deve ser interrompida; qualquer reinício necessário restringe-se aos novos servidores Jupyter.

## Validação das conexões Colab → Jupyter → WSL2 (22/12/2026)

As células diagnósticas de ambos os notebooks retornaram Python 3.10.12 do venv dedicado, kernel Linux 6.18.33.2-microsoft-standard-WSL2, arquitetura x86_64 e Docker 29.10.2. Cada célula apresentou seu respectivo diretório experimental, e ambas listaram o mesmo container de controle da campanha original em execução havia 13 horas. CPU: 8 processadores; RAM: 15 GiB totais, 13 GiB disponíveis; swap: 4 GiB sem uso no instante das medições.

Validação concluída: conexões dos dois notebooks, execução local, acesso ao Docker, diretórios distintos e presença do container original ativo no momento observado. O progresso e a conclusão do P3_Random não foram medidos nesta verificação. O venv e o Docker são compartilhados; nenhum novo treinamento foi iniciado. A renovação dos tokens foi recomendada, mas não confirmada; nenhum token, hostname privado ou caminho absoluto pessoal foi publicado.

[Registro completo e checklist 6/6 (22/12/2026)](validacao_conexao_colab_wsl2_2026-12-22.md).
