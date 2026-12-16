# Uma skill de testes ajuda um agente de IA a testar melhor?

Quasi-experimento da disciplina CPS820. Cada participante usou um agente de programação para criar testes unitários da classe `Connection`, da biblioteca [h11](https://github.com/python-hyper/h11). Parte deles recebeu a skill `python-testing-patterns`, um arquivo de instruções sobre testes em Python que o agente pode carregar.

Este repositório reúne o código base, o que cada sessão produziu, as respostas ao questionário e a análise dos resultados.

> **Uso interno.** Há dados por sessão, incluindo respostas dos participantes. Antes de compartilhar fora da equipe, retire `analise/dados_derivados/`, os documentos de coleta e as transcrições, inclusive do histórico do git.

## Resultado

**A skill não mostrou ganho, e o estudo é inconclusivo.** Os dados não permitem dizer que ela ajudou nem que atrapalhou.

| | Com skill (5 sessões) | Controle (4 sessões) |
| --- | ---: | ---: |
| Cobertura média de ramos de `h11.Connection`, suíte como entregue | 14,4% | 36,3% |
| Testes por sessão que passam e verificam comportamento | 1,6 | 6,5 |

A diferença de cobertura é compatível com o acaso (p exato = 0,31, intervalo de 96,8% de confiança de −58,5 a +18,3 pontos percentuais). Os grupos também já eram diferentes antes da sessão: os quatro participantes do controle programavam havia mais de cinco anos, contra um dos cinco com skill.

![Cobertura média de ramos por grupo, com a suíte como entregue e após correções](analise/notebooks/figuras/alocacao_cobertura_ramos.png)

*A haste vai até um desvio-padrão acima da média. "Após correções" é uma análise de sensibilidade, explicada em [como as medidas foram obtidas](analise/metodo_medicao.md).*

Outros achados, todos exploratórios:

- **Ler a dependência certa acompanha a cobertura.** Nas três sessões em que o agente leu `_events.py` antes do primeiro teste, a cobertura média foi de 54,5%, contra 8,9% nas outras seis. É uma hipótese para um próximo estudo.
- **Quantidade não indica qualidade.** Dos 300 testes entregues, 34 (11,3%) passam e verificam comportamento.
- **As falhas eram dos testes.** Nenhuma das 33 falhas observadas aponta problema no h11. A conta inclui 20 que só apareceram depois de consertar duas suítes que não rodavam.
- **A declaração final do agente não serve como medida.** Ela confere com a medição em três das nove sessões.

A discussão completa está em [insights.md](analise/insights.md).

## Como o experimento foi feito

| | |
| --- | --- |
| **Tarefa** | Criar testes unitários para `h11.Connection`, em [`src/_connection.py`](src/_connection.py), conversando com o agente |
| **Agente e modelo** | [opencode](https://opencode.ai) com Qwen3.5:9b, servido por Ollama |
| **Skill** | [`python-testing-patterns`](.opencode/skills/python-testing-patterns/SKILL.md). Quem a recebeu podia decidir se e quando usá-la |
| **Alocação** | Por conveniência, sem sorteio nem formação de pares |
| **Sessões** | Uma por participante, de 19 a 28 minutos, entre 25/11 e 09/12/2026 |
| **Desfecho principal** | Cobertura de ramos da classe, com a suíte do jeito que foi entregue |
| **Unidade de análise** | A sessão |

Todas as sessões partiram do mesmo código: o h11 sem a suíte de testes original, na raiz deste repositório. A configuração do agente, em [`opencode.json`](opencode.json), negava a edição de arquivos em `src/`.

**Uma sessão foi excluída.** Foram dez sessões, mas o termo de consentimento de uma delas, do grupo com skill, não foi assinado. Os dados dela não entram na análise nem neste repositório, e por isso a numeração pula o `exp3`.

## O que há no repositório

```text
src/, tests/, .opencode/    código base e skill, iguais para todas as sessões
experimentos/               o que cada sessão produziu, com a transcrição
analises_usuario.md         notas e decisões do pesquisador
analise/insights.md         síntese dos resultados e limites
analise/metodo_medicao.md   como as medidas foram obtidas
analise/notebooks/          notebooks com saídas salvas e figuras
analise/scripts/            scripts de medição
analise/dados_derivados/    dados por sessão: questionário, alocação, processo e medidas
```

- [Sessões do experimento](experimentos/README.md)
- [Índice dos notebooks](analise/notebooks/README.md)
- [Respostas ao questionário](analise/dados_derivados/caracterizacao_participantes.csv) · [Alocação](analise/dados_derivados/alocacao.csv) · [Processo de cada sessão](analise/dados_derivados/processo_sessoes.csv)
- [Classificação das 33 falhas](analise/classificacao_falhas_suites.md) · [Diagnóstico](analise/diagnostico_falhas_suites.md) · [Validação das suítes](analise/validacao_suites.md)
- [Manifesto](analise/manifesto_execucoes.csv) · [Auditoria](analise/auditoria.md) · [Decisões](analise/decisoes.md), registros feitos antes da alocação confirmada
- [Grafo de fluxo de controle de `h11.Connection`](analise/notebooks/figuras/gfc_connection/README.md)

## Refazer a medição e a análise

Com o [uv](https://docs.astral.sh/uv/) instalado, o comando abaixo roda as nove suítes como foram entregues e mede a cobertura de ramos:

```sh
uv run --no-project --python 3.11 --with pytest==9.2.0 --with coverage==7.18.0 \
    python analise/scripts/medir_suites_entregues.py
```

Os notebooks trazem as saídas salvas. Para executá-los:

```sh
cd analise/notebooks
uv sync --locked
uv run --locked python -m ipykernel install --sys-prefix --name cps820 --display-name 'Python (CPS820)'
uv run --locked jupyter notebook
```

## Limites

- **Amostra pequena.** Com cinco e quatro sessões, só uma diferença muito grande seria detectada.
- **Sem sorteio.** A alocação por conveniência e o desequilíbrio de experiência impedem conclusões causais.
- **Skill acessível a todos.** O arquivo estava no código base de todas as sessões. As transcrições do controle não mostram nenhuma leitura dele.
- **Skill incompleta.** O `SKILL.md` usado cita dois arquivos de referência que não existem no repositório.
- **Codificação por IA.** As transcrições e os testes foram classificados por IA, sem segundo avaliador. Os insights e parte dos notebooks também foram escritos com IA.

## Licença e créditos

O h11 foi criado por Nathaniel J. Smith e colaboradores e é distribuído sob a [licença MIT](LICENSE.txt).
