# Notebooks de análise do CPS820

Todos os resultados são **agregados por grupo**: com skill (n=5) e controle (n=4). Nenhuma figura, tabela ou texto dos notebooks separa ou identifica participantes. Os CSVs de entrada têm uma linha por sessão e são de uso interno.

Os notebooks 01, 03 e 04 foram retirados porque não podiam ser agregados. O 01 dividia o grupo com skill em três e dois participantes, o 03 mostrava o perfil e os pares de cada um, e o 04 comparava recortes de uma a três pessoas. Os demais mantêm a numeração.

O [notebook inicial](00_carregar_dados.ipynb) carrega a visão geral e a caracterização, valida o vínculo entre elas e guarda a referência `REF-H11` separadamente.

A [comparação em dois grupos](02_comparacao_dois_grupos.ipynb) e sua [figura em PNG](figuras/comparacao_dois_grupos.png) mostram cobertura de ramos, escore de mutação, número de testes e percentual de testes falhos, com a suíte original do h11 como referência.

## Figuras para a discussão dos resultados

| Notebook | Figuras exportadas |
| --- | --- |
| [05 · Balanceamento dos perfis](05_balanceamento_perfis.ipynb) | [Distribuições das seis respostas de caracterização](figuras/balanceamento_perfis.png) |
| [06 · Relações entre métricas](06_relacoes_metricas.ipynb) | Só tabela: correlações entre testes, cobertura e mutação |
| [07 · Cobertura por método](07_cobertura_por_metodo.ipynb) | [Mapa por método e grupo](figuras/cobertura_por_metodo.png) · [Frequência de cobertura dos ramos](figuras/frequencia_cobertura_ramos.png) |
| [08 · Análise de sensibilidade](08_analise_sensibilidade.ipynb) | [Diferenças entre os grupos](figuras/sensibilidade_diferencas.png) |
| [09 · Composição das suítes e da mutação](09_composicao_suites_mutacao.ipynb) | [Casos de teste por desfecho](figuras/composicao_suites.png) · [Mutantes por desfecho](figuras/composicao_mutacao.png) |

Os notebooks 05 a 09 geram as figuras e tabelas a partir dos CSVs existentes. Cada notebook pode ser executado no kernel **Python (CPS820)**, com as funções comuns em `apoio_visualizacoes.py`.

## Notebooks com a alocação confirmada

Os notebooks 10 a 12 usam a alocação informada pela equipe em 16/12/2026, medem as suítes como foram entregues e não usam mutação. Uma sessão com skill foi excluída do estudo. A síntese está em [insights.md](../insights.md).

| Notebook | Figuras exportadas |
| --- | --- |
| [10 · Alocação e comparação](10_alocacao_e_comparacao.ipynb) | [Cobertura por grupo](figuras/alocacao_cobertura_ramos.png) · [Diferenças iniciais](figuras/alocacao_diferencas_iniciais.png) |
| [11 · Processo das sessões](11_processo_das_sessoes.ipynb) | [Fatores associados à cobertura](figuras/processo_associacoes.png) |
| [12 · O que os testes verificam](12_o_que_os_testes_verificam.ipynb) | [Testes por classe de verificação](figuras/testes_o_que_verificam.png) |

As contas exatas ficam em `estatistica_exata.py`, e os dados e convenções comuns em `apoio_alocacao.py`.

## Ambiente

O ambiente usa Python 3.11, Jupyter Notebook, pandas e Matplotlib. As versões das dependências estão em `uv.lock`.

Para abrir o notebook a partir da raiz do workspace, execute o comando abaixo e selecione `00_carregar_dados.ipynb` com o kernel **Python (CPS820)**.

```sh
cd analise/notebooks
uv run --locked jupyter notebook
```

Se estiver recriando o ambiente em outra máquina, sincronize as dependências e registre o kernel no próprio ambiente virtual.

```sh
cd analise/notebooks
uv sync --locked
uv run --locked python -m ipykernel install --sys-prefix --name cps820 --display-name 'Python (CPS820)'
```
