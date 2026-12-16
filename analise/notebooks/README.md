# Notebooks de análise do CPS820

O [notebook inicial](00_carregar_dados.ipynb) carrega a [visão geral](../dados_derivados/resumo_execucoes.csv) e a [caracterização dos participantes](../dados_derivados/caracterizacao_participantes.csv). Ele valida o vínculo por `execucao_id`, seleciona as execuções em análise com baseline aprovado e guarda a referência `REF-H11` separadamente. Os CSVs são lidos no local em que foram gerados.

O [notebook de comparação](01_comparacao_grupos.ipynb) usa a visão geral para comparar cobertura de ramos, escore de mutação, número de testes e percentual de testes falhos sobre o total anterior às exclusões. A [figura em PNG](figuras/comparacao_grupos.png) mostra a média e a mediana dos grupos experimentais nos quatro painéis, com linhas horizontais entre os grupos.

A [versão em dois grupos](02_comparacao_dois_grupos.ipynb) e sua [figura em PNG](figuras/comparacao_dois_grupos.png) reúnem menção e uso declarado no grupo **Com skill (n=5)** e casos sem indício explícito de uso no grupo **Sem skill (n=4)**. A suíte original do h11 aparece em uma faixa própria de referência.

O [notebook de perfis e pareamento](03_perfis_e_pareamento.ipynb) agrupa os dez participantes pelas respostas de caracterização. O [dendrograma](figuras/perfis_participantes.png) apresenta os perfis e a [matriz de distâncias](figuras/distancias_entre_grupos.png) mostra os pares possíveis entre os nove participantes em análise. O pareamento é exploratório e usa os grupos analíticos do notebook 02. A alocação original segue sem registro no CSV.

O [notebook de comparação por perfil](04_comparacao_por_perfil.ipynb) apresenta os quatro gráficos com a referência original do h11 para cada recorte de caracterização. As figuras dos [conjuntos A](figuras/comparacao_conjunto_a.png), [B](figuras/comparacao_conjunto_b.png) e [C](figuras/comparacao_conjunto_c.png) usam a mesma escala para cada métrica.

## Figuras para a discussão dos resultados

| Notebook | Figuras exportadas |
| --- | --- |
| [05 · Balanceamento dos perfis](05_balanceamento_perfis.ipynb) | [Distribuições das seis respostas de caracterização](figuras/balanceamento_perfis.png) |
| [06 · Relações entre métricas](06_relacoes_metricas.ipynb) | [Quatro dispersões de testes, cobertura e mutação](figuras/relacoes_metricas.png) |
| [07 · Cobertura por método](07_cobertura_por_metodo.ipynb) | [Mapa de calor por método](figuras/cobertura_por_metodo.png) · [Frequência de cobertura dos ramos](figuras/frequencia_cobertura_ramos.png) |
| [08 · Análise de sensibilidade](08_analise_sensibilidade.ipynb) | [Contrastes de cobertura](figuras/sensibilidade_cobertura_ramos.png) · [Contrastes de mutação](figuras/sensibilidade_escore_mutacao.png) |
| [09 · Composição das suítes e da mutação](09_composicao_suites_mutacao.ipynb) | [Casos de teste por desfecho](figuras/composicao_suites.png) · [Mutantes por desfecho e denominador](figuras/composicao_mutacao.png) |

Os notebooks 05 a 09 geram as figuras e tabelas a partir dos CSVs existentes. Cada notebook pode ser executado no kernel **Python (CPS820)**, com as funções comuns em `apoio_visualizacoes.py`.

## Notebooks com a alocação confirmada

Os notebooks 10 a 12 usam a [alocação informada pela equipe](../dados_derivados/alocacao.csv) em 16/12/2026, medem as suítes como foram entregues e não usam mutação. O exp3 fica fora por falta de resposta ao questionário de caracterização. A síntese está em [insights.md](../insights.md).

| Notebook | Figuras exportadas |
| --- | --- |
| [10 · Alocação e comparação](10_alocacao_e_comparacao.ipynb) | [Cobertura por grupo](figuras/alocacao_cobertura_ramos.png) · [Regras de análise](figuras/alocacao_regras_de_analise.png) · [Diferenças iniciais](figuras/alocacao_diferencas_iniciais.png) |
| [11 · Processo das sessões](11_processo_das_sessoes.ipynb) | [Fatos das transcrições e cobertura](figuras/processo_fatos_e_cobertura.png) |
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
