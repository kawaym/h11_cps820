# Coleta de cobertura e mutação de h11.Connection

A branch contém os CSVs e o registro de integridade. As referências a `fontes/` apontam para o acervo interno de coleta da equipe. A reprodução dos notebooks usa os CSVs incluídos.

O [CSV geral](../resumo_execucoes.csv) reúne os resultados da classe `h11.Connection` das suítes após as intervenções autorizadas nas [notas do pesquisador](../../analises_usuario.md#decisão-individual-do-pesquisador-sobre-os-testes-inválidos). O `exp3` permanece na visão geral como descartado provisoriamente. O [CSV de caracterização](../caracterizacao_participantes.csv) pode ser associado pelo campo `execucao_id`.

Cada diretório em `fontes/` guarda a cópia congelada do código e dos testes (`snapshot.tar.gz`), os metadados, a configuração, a cobertura em JSON, a sessão SQLite do Cosmic Ray, a exportação JSON Lines e os logs. O `sha_codigo` é o commit base da worktree. O `hash_suite` identifica os arquivos de teste e a configuração copiados da worktree, incluindo exclusões de casos ainda fora do commit. Os metadados também registram separadamente o hash dos arquivos de produção. Os questionários e os exports das sessões ficam fora das cópias executadas.

## Suíte original de referência

A linha `REF-H11`, com `tipo_execucao=referencia`, corresponde aos 78 testes da suíte original `h11/tests` no clone de [python-hyper/h11](https://github.com/python-hyper/h11) no commit `62c5068c971579d61fa1b55373390e12f25fd856`. O arquivo medido é `h11/_connection.py`, byte a byte igual ao `src/_connection.py` dos experimentos. O snapshot da referência corresponde ao commit upstream, e as 412 especificações de mutação coincidem com as dos experimentos após normalizar o caminho do arquivo. Ambos os testes de integração com `127.0.0.1` foram executados com a permissão local necessária. [Metadados da referência](fontes/h11-original/metadados.json) · [Baseline do pytest](fontes/h11-original/coverage-run.log)

## Verificação após o desligamento

As nove sessões SQLite passaram na verificação de integridade e de chaves estrangeiras, com 412 tarefas e 412 resultados completos por sessão. Os exports JSON Lines vazios de `exp5`, `exp6` e `exp7` foram regenerados dos respectivos bancos. Os seis demais coincidiram byte a byte com uma nova exportação. Reexecutei a cobertura nos nove snapshots e obtive os mesmos resultados por arquivo, classe e função e as mesmas contagens do pytest. A conferência dos snapshots confirmou igualdade dos arquivos Python em `src/` entre os nove experimentos. O arquivo `src/plan.md`, presente apenas no `exp7`, explica a diferença no hash da árvore completa de `src/`. [Registro e hashes da verificação](verificacao_integridade.json)

## Execução e critérios

- Coverage.py e Cosmic Ray executaram a mesma seleção do pytest para cada experimento. O caminho de teste de `exp1` e `exp10` foi passado explicitamente e consta nos metadados. A configuração desativa carregamento automático de plugins do pytest e grava cobertura de linhas e ramos.
- O Coverage.py fornece a região de classe `Connection` no JSON. A cobertura de linhas divide as linhas cobertas pelas executáveis. A de ramos divide os arcos cobertos pelo total de arcos. O percentual combinado permanece em coluna própria.
- O Cosmic Ray gerou mutantes para `src/_connection.py` nos experimentos e `h11/_connection.py` na referência. O escore da classe usa as tarefas cujas alterações estão inteiramente dentro da definição de `Connection` no arquivo. As tarefas restantes permanecem no CSV detalhado, com o escopo identificado.
- O escore é `100 × mortos elegíveis / (mortos elegíveis + sobreviventes)`. Um morto elegível tem executor normal, desfecho `killed`, pelo menos uma falha durante a chamada de teste e o mesmo número de testes coletados que no baseline, com coleta, preparação e encerramento dos testes sem erro. Um sobrevivente elegível tem executor normal, saída zero do pytest, mesmo total coletado e pelo menos um teste aprovado. A classificação distingue timeouts, incompetentes, erros do executor, erros na coleta ou no comando, erros em `setup` ou `teardown`, tarefas puladas, sem teste, pendentes e indeterminadas. Os erros de `setup` ou `teardown` e as mudanças no total coletado entram em `mutantes_erros_coleta_ou_comando`.
- `NA` no CSV geral sinaliza informação indisponível, inaplicável ou denominador zero. A coluna `motivo_dado_ausente` registra o motivo. A decisão de exclusão de testes e o registro de alocação da skill são campos independentes.

Os cinco CSVs deste diretório preservam as linhas e arcos de cobertura e os resultados e posições das mutações. Os detalhes são ligados ao resumo por `medicao_id`. Nas tabelas de mutação, `medicao_id` e `job_id` identificam a tarefa em conjunto.

## Reprodução

Os scripts [de coleta](../../scripts/coletar_medidas.py) e [de consolidação](../../scripts/consolidar_coleta.py) são executados a partir da raiz do workspace. A coleta abaixo exige um diretório de fontes novo. A consolidação atualiza o CSV geral com os dados das fontes informadas. Para reproduzir a consolidação da coleta já registrada, use `analise/dados_derivados/coleta_final/fontes` como entrada de `consolidar_coleta.py`.

```sh
.venv-analise/bin/python analise/scripts/coletar_medidas.py \
  --fontes analise/dados_derivados/coleta_repetida/fontes --processos 9
.venv-analise/bin/python analise/scripts/coletar_medidas.py \
  --fontes analise/dados_derivados/coleta_repetida/fontes --referencia
.venv-analise/bin/python analise/scripts/consolidar_coleta.py \
  --fontes analise/dados_derivados/coleta_repetida/fontes
```
