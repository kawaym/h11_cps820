# Análise do quasi-experimento CPS820

Branch de trabalho interno da equipe. A análise reúne os resultados de cobertura e mutação das suítes produzidas para `h11.Connection` nas sessões sobre a skill `python-testing-patterns`.

| Material | Onde encontrar |
| --- | --- |
| Insights com a alocação confirmada, assinados como feitos por IA | [Insights](analise/insights.md) |
| Notebooks e figuras, com resultados agregados por grupo | [Índice da análise](analise/notebooks/README.md) |
| Gráficos sem executar código | [Figuras em PNG e SVG](analise/notebooks/figuras/) |
| Grafo de fluxo de controle | [Mapa e painéis](analise/notebooks/figuras/gfc_connection/README.md) |
| Dados de entrada, por sessão (uso interno) | [Resumo das execuções](analise/dados_derivados/resumo_execucoes.csv) · [Caracterização](analise/dados_derivados/caracterizacao_participantes.csv) · [Coleta detalhada](analise/dados_derivados/coleta_final/) |
| Relatório assinado como feito por IA | [Classificação das falhas das suítes](analise/classificacao_falhas_suites.md) |
| Notas do pesquisador | [Anotações e decisões](analises_usuario.md) |
| Procedência das medições | [Manifesto](analise/manifesto_execucoes.csv) · [Auditoria](analise/auditoria.md) · [Decisões](analise/decisoes.md) |

## Executar os notebooks

Após clonar esta branch e instalar o [uv](https://docs.astral.sh/uv/), execute a partir da raiz do clone.

```sh
cd analise/notebooks
uv sync --locked
uv run --locked python -m ipykernel install --sys-prefix --name cps820 --display-name 'Python (CPS820)'
uv run --locked jupyter notebook
```

Selecione o kernel **Python (CPS820)**. O projeto usa Python 3.11 e a resolução de dependências está em `analise/notebooks/uv.lock`. Os notebooks leem os CSVs incluídos e salvam as figuras em `analise/notebooks/figuras/`. O GitHub também exibe as saídas salvas dos notebooks.

## Escopo desta cópia

Os resultados dos notebooks e dos insights são agregados por grupo. Os arquivos de entrada e os documentos de coleta ainda trazem identificadores internos de sessão e respostas de caracterização. Mantenha o acesso restrito à equipe. As referências a `fontes/`, aos exports locais e às versões experimentalmente corrigidas pertencem ao acervo interno de coleta. Os scripts de coleta e consolidação são mantidos como documentação da medição e dependem desse acervo para reexecutar o experimento. A análise dos notebooks usa os dados derivados abaixo de `analise/dados_derivados/`.
