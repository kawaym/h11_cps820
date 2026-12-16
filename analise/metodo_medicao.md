# Como as medidas foram obtidas

Há duas medidas das mesmas nove suítes, sempre sobre a classe `h11.Connection` em `src/_connection.py`.

| Medida | O que entra | Notebooks |
| --- | --- | --- |
| **Como entregue** | A suíte do jeito que a sessão a deixou, executada uma vez | 10 a 12 e parte do 08 |
| **Após correções** | A suíte com a coleta de duas sessões consertada e 33 testes inválidos excluídos | 02 a 09 |

## Como entregue

É a medida do resultado principal. O script [medir_suites_entregues.py](scripts/medir_suites_entregues.py) junta os arquivos de cada sessão ao código base, roda o pytest uma vez com cobertura de ramos e classifica cada teste pela leitura do código. Usa Python 3.11, pytest 9.2.0 e Coverage.py 7.18.0.

## Após correções

As correções foram feitas depois das sessões, por decisão dos pesquisadores.

- **Coleta.** Duas suítes não chegavam a rodar, uma por erro de sintaxe e outra por erro de importação. Foi feita só a mudança mínima para o pytest iniciar.
- **Exclusão.** Os 33 testes que falhavam foram classificados como inválidos, porque o defeito estava no próprio teste, e saíram da execução. Reescrevê-los mudaria o que a sessão produziu.

Em `experimentos/` estão as suítes originais. As correções estão descritas nas [notas do pesquisador](../analises_usuario.md), e as falhas, na [classificação teste a teste](classificacao_falhas_suites.md). Os dados medidos estão em [dados_derivados/coleta_final](dados_derivados/coleta_final/README.md).

### Critérios

- Coverage.py e Cosmic Ray executaram a mesma seleção do pytest para cada suíte, com Python 3.11.14, pytest 9.2.0, Coverage.py 7.18.0 e Cosmic Ray 8.9.0.
- A cobertura de linhas divide as linhas cobertas pelas executáveis. A de ramos divide os arcos cobertos pelo total de arcos.
- O Cosmic Ray gerou 412 mutantes para o módulo. O escore usa só as alterações inteiramente dentro da classe `Connection`.
- O escore é `100 × mortos elegíveis / (mortos elegíveis + sobreviventes)`. Um morto elegível tem pelo menos uma falha durante a chamada de teste e o mesmo número de testes coletados que no código original, sem erro de coleta, preparação ou encerramento. Timeouts e erros do executor ficam fora da conta.

### Suíte original de referência

A linha de referência das figuras corresponde aos 78 testes da suíte original do h11, no commit [`62c5068`](https://github.com/python-hyper/h11/tree/62c5068c971579d61fa1b55373390e12f25fd856). O `_connection.py` desse commit é byte a byte igual ao `src/_connection.py` dos experimentos.

## Scripts

| Script | Papel | Roda a partir deste repositório? |
| --- | --- | --- |
| [medir_suites_entregues.py](scripts/medir_suites_entregues.py) | Mede as suítes como entregues | Sim |
| [gerar_gfc_connection.py](scripts/gerar_gfc_connection.py) | Desenha o grafo de fluxo de controle | Sim, com o Graphviz instalado |
| [coletar_medidas.py](scripts/coletar_medidas.py), [pytest_instrumentado.py](scripts/pytest_instrumentado.py), [consolidar_coleta.py](scripts/consolidar_coleta.py) e [preparar_medidas.py](scripts/preparar_medidas.py) | Coleta e consolidação de cobertura e mutação | Não. Dependem das versões corrigidas e servem de documentação |
