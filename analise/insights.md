# Insights do experimento: agente com e sem skill

Este documento reúne o que a análise do branch `analise-resultados` já mostrava e o que muda com a alocação confirmada pela equipe em 16/12/2026. Nenhum resultado novo depende de teste de mutação.

## Em poucas linhas

- **A skill não mostrou ganho.** O grupo com skill cobriu em média 14,4% dos ramos de `h11.Connection`, e o controle, 36,3%. A diferença é compatível com o acaso (p = 0,31), a alocação foi por conveniência e os grupos já eram diferentes antes da sessão. Os dados não permitem dizer que a skill ajudou nem que atrapalhou.
- **As três melhores sessões têm duas coisas em comum.** O agente leu `_events.py` antes do primeiro teste e rodou o pytest. Isso aconteceu nos dois grupos e é a hipótese mais promissora para um próximo estudo.
- **Só 34 dos 300 testes entregues (11,3%) passam e verificam comportamento.**

## O que mudou na base da análise

- **Sessões válidas.** São nove: cinco com skill (exp1, exp4, exp7, exp8 e exp10) e quatro de controle (exp2, exp5, exp6 e exp9), registradas em [alocacao.csv](dados_derivados/alocacao.csv). O exp3 foi excluído por falta de resposta ao questionário de caracterização. Os grupos são os mesmos que o branch já usava. Só o [notebook 03](notebooks/03_perfis_e_pareamento.ipynb) ainda inclui a resposta atribuída ao exp3, no agrupamento de perfis, e ele mesmo mostra que sem ela os grupos dos outros nove não mudam.
- **Alocação.** Foi feita por conveniência. Quem recebeu a skill era livre para usá-la ou não. Todas as sessões usaram o mesmo modelo.
- **Resultado principal.** Passa a ser a cobertura de ramos da suíte **como entregue**, sem correção nem exclusão. A versão corrigida entra como análise de sensibilidade.
- **Unidade.** É a sessão. Os testes de uma mesma sessão saem da mesma conversa e não contam como observações separadas.

## O que o branch já mostrava

| Insight | Onde |
| --- | --- |
| As 33 falhas observadas são defeitos dos testes. Nenhuma aponta problema no h11. | [Classificação das falhas](classificacao_falhas_suites.md) |
| O exp3, agora excluído, testou uma API inventada. O agente descreveu `producer_consumer` sem ter lido o código, e os 20 testes falham. | [Notas do pesquisador](../analises_usuario.md) |
| No exp5, 43 dos 73 testes exercitam funções escritas pelo próprio agente, e não o h11. | [Diagnóstico](diagnostico_falhas_suites.md) |
| Os 77,8% de cobertura informados no exp7 medem os próprios arquivos de teste. | [Auditoria](auditoria.md) |
| A validação feita na sessão nem sempre é a do arquivo entregue (exp2, exp4, exp5 e exp6). | [Diagnóstico](diagnostico_falhas_suites.md) |
| O exp7 tem 70 testes e cobre 4 ramos. O exp9 tem 5 testes e cobre 42. | [Notebook 06](notebooks/06_relacoes_metricas.ipynb) |
| Dos 82 ramos, 21 não são alcançados por nenhuma suíte. | [Notebook 07](notebooks/07_cobertura_por_metodo.ipynb) |
| A média com skill fica abaixo em quase todos os recortes. A exceção é o conjunto A, com 2 sessões contra 1. | [Notebook 08](notebooks/08_analise_sensibilidade.ipynb) |

## Insights novos

Cada item termina com a força da evidência. **Medido** é um fato verificável nos arquivos. **Hipótese** é uma explicação compatível com os dados, encontrada depois de vê-los.

### Comparação entre os grupos · [notebook 10](notebooks/10_alocacao_e_comparacao.ipynb)

1. **A cobertura média foi menor com skill, e a diferença é compatível com o acaso.** A sessão com skill cobre mais ramos em 5,5 dos 20 pares possíveis (empate vale meio), quando o esperado sem efeito é 10 (p = 0,31). O intervalo da diferença vai de −58,5 a +18,3 pontos. *Medido, inconclusivo.*
2. **O p abaixo de 0,05 depende de dois consertos.** Na versão corrigida pelos pesquisadores o p é 0,048. Se só o exp4 voltar a contar como foi entregue, ele sobe para 0,063. Se só o exp5 voltar, para 0,37. De 12 combinações de regras, 3 ficam abaixo de 0,05 e nenhuma favorece a skill. *Medido.*
3. **Os grupos já eram diferentes antes da sessão.** Os quatro do controle programam há mais de cinco anos, contra um dos cinco com skill (p = 0,048). O controle também declara mais uso de pytest (p = 0,19). Isso impede atribuir a diferença só à skill, mas também não a explica sozinho: o exp1 programa há menos de um ano e cobriu 48,8%, e o exp10 programa há mais de cinco e cobriu 7,3%. *Medido.*
4. **O uso da skill nas transcrições bate com a alocação.** Os cinco participantes com skill a mencionaram, e nas quatro sessões de controle a palavra nem aparece. Comparar por alocação ou por uso dá os mesmos grupos. No exp4 e no exp7 o agente declara o uso, e no exp10 o texto da skill está anexado à mensagem. No exp1 e no exp8 o indício, além da menção, é o vocabulário que ela ensina (Arrange/Act/Assert e `@pytest.mark.slow`), ausente em todo o controle. O exp7 a acionou tarde, depois de cinco testes prontos. Contando-o como controle, a diferença cai de 21,9 para 13,2 pontos. *Medido.*
5. **O acionamento da skill não deixa rastro no export.** No banco local do opencode, a mensagem do exp10 traz o texto completo do `SKILL.md` anexado, sem chamada de ferramenta registrada. Isso explica por que a auditoria encontrou zero chamadas e classificou o uso como indeterminado. *Medido no exp10, inferido nas demais.*
6. **A skill avaliada estava incompleta.** O `SKILL.md` manda consultar dois arquivos em `references/` que não existem em nenhuma das dez branches. *Medido.*

### Processo das sessões · [notebook 11](notebooks/11_processo_das_sessoes.ipynb)

7. **Ler `_events.py` e rodar pytest separam as melhores sessões.** O exp6 (63,4%), o exp9 (51,2%) e o exp1 (48,8%) fizeram as duas coisas, e nenhuma outra passou de 30,5%. Só essas três suítes executam `send`, que depende dos eventos definidos naquele arquivo. Entre 16 fatores, a leitura é o mais associado à cobertura (ρ = +0,83, p = 0,024), mas não resiste à correção por múltiplos testes (p = 0,38). *Hipótese.*
8. **O ambiente barrou metade das tentativas de rodar os testes.** As oito sessões que tentaram toparam com pytest ausente, e só quatro contornaram. O `pyproject.toml` declara o pytest, mas nenhum arquivo diz ao agente que ele fica no `.venv` nem qual comando usar. *Medido.*
9. **A declaração final do agente não serve como medida.** Das nove sessões, três conferem com a medição, duas conferem em parte e quatro não conferem. As três que conferem rodaram pytest. *Medido.*

### Testes entregues · [notebook 12](notebooks/12_o_que_os_testes_verificam.ipynb)

10. **Quantidade de testes não indica qualidade.** O número de testes entregues não acompanha a cobertura (ρ = −0,39). O número de testes que verificam comportamento acompanha (ρ = +0,90), e também é menor com skill: 1,6 por sessão contra 6,5 (p = 0,21). *Medido.*
11. **A skill marcou mais a conversa do que o produto.** Nenhum arquivo de teste entregue traz os comentários Arrange/Act/Assert que ela ensina. O `conftest.py` que ela sugere só aparece em exp4 e exp8, e nos dois chegou a quebrar a execução. No exp4 ficou quebrado até a entrega. *Medido.*
12. **Os exemplos da skill podem ter ensinado testes vazios.** Os 14 testes sem corpo estão em três sessões que a acionaram (exp4, exp7 e exp8), e 12 dos 23 exemplos do `SKILL.md` também não têm corpo. Com nove sessões o p é 0,17. *Hipótese.*

## Como escrever no relatório

Sugestão para o método:

> Foram dez sessões, uma por participante. Uma sessão do grupo com skill foi excluída por falta de resposta ao questionário de caracterização, restando cinco com skill e quatro de controle. A alocação foi por conveniência, e quem recebeu a skill podia decidir se e quando usá-la. As transcrições mostram que os cinco a acionaram, um deles só depois dos primeiros testes, e que nenhum participante do controle o fez. Todas as sessões usaram o mesmo modelo. O desfecho é a cobertura de ramos de `h11.Connection` pela suíte como entregue. Para cada par formado por uma sessão de cada grupo, contamos qual cobriu mais ramos. O valor-p é exato: a proporção das 126 divisões possíveis das nove sessões em grupos de 5 e 4 com um placar tão desequilibrado quanto o observado (teste de Mann–Whitney). A unidade de análise é a sessão. As demais análises são exploratórias.

Sugestão para o resultado:

> O grupo com skill cobriu em média 14,4% dos ramos, e o controle, 36,3% (5,5 vitórias em 20 pares, p = 0,31, intervalo de 96,8% de confiança de −58,5 a +18,3 pontos percentuais). Com nove sessões, o resultado é inconclusivo. Incluir a sessão excluída não muda a conclusão (12,0% contra 36,3%, p = 0,24). Como a alocação foi por conveniência e os grupos diferiam em experiência de programação, a diferença não pode ser atribuída à skill.

| Evite | Prefira |
| --- | --- |
| "A skill piorou os testes." | "Não encontramos evidência de ganho com a skill." |
| "p > 0,05, logo a skill não tem efeito." | "O estudo só conseguiria detectar diferenças muito grandes." |
| "8 de 136 testes úteis contra 26 de 164, p < 0,01." | "1,6 contra 6,5 testes úteis por sessão, p = 0,21." |
| "Ler `_events.py` aumenta a cobertura." | "Nas três maiores coberturas o agente leu `_events.py`, o que sugere uma hipótese a testar." |

## Por que a mutação ficou de fora

Um mutante em uma linha que nenhum teste executa sempre sobrevive, então o escore de mutação repete boa parte do que a cobertura já diz. Nas nove suítes medidas, as duas medidas ordenam as sessões quase do mesmo jeito (ρ = +0,85). Deixá-la de fora não muda a conclusão e dispensa justificar mais um instrumento.

No lugar dela, a análise cruza quatro fontes obtidas de formas diferentes:

| Fonte | Como foi obtida | Pergunta que responde |
| --- | --- | --- |
| Questionário | Respostas dadas antes da tarefa | Os grupos eram parecidos? |
| Transcrições | Leitura dos exports, com a linha de cada fato anotada | O que o agente fez? |
| Execução | Pytest e Coverage.py na suíte como entregue | Quanto do código roda? |
| Código dos testes | Regra automática de leitura | O que cada teste pode reprovar? |

As quatro fontes falam das mesmas nove sessões. Quando concordam, a descrição dessas sessões fica mais confiável, mas a amostra continua do mesmo tamanho.

## Limites

- **Amostra.** Com 5 e 4 sessões, sem empates, só um placar de 1 ou menos em 20 (ou de 19 ou mais) chega a p < 0,05.
- **Alocação por conveniência.** Sem sorteio, o valor-p só descreve o quanto o placar seria incomum se a divisão tivesse sido ao acaso. Ele não sustenta conclusão causal.
- **Skill disponível a todos.** O arquivo estava no repositório de todas as sessões, inclusive as de controle. As transcrições de controle não mostram nenhuma leitura dele.
- **Análises exploratórias.** Os achados sobre processo surgiram depois de ver os dados.
- **Leitura única.** As transcrições e os testes foram codificados por IA, sem segundo avaliador. As linhas de evidência estão em [processo_sessoes.csv](dados_derivados/processo_sessoes.csv) para conferência.
- **Respostas cortadas.** No exp7, 19 das 37 mensagens são só "continue", porque as respostas vinham cortadas.
- **Ambiente.** O `.venv` mudou entre as sessões. O exp1 encontrou pytest instalado, e o exp6, um dia depois, precisou instalá-lo.
- **Modelo.** A equipe confirma que foi o mesmo em todas as sessões, mas os exports não o registram. No banco local, o exp10 aparece com `qweb35.:256k` (Ollama), nome diferente do exemplo em `.env.example` (`qwen3.5:9b_128k_1`). O relatório precisa citar o nome e a janela de contexto corretos.

## Para uma replicação

1. Congelar o ambiente e o modelo, com uma cópia limpa por sessão, e informar ao agente o comando para rodar os testes.
2. Entregar a skill completa e registrar o acionamento. No controle, retirá-la do repositório.
3. Sortear dentro de blocos com experiência parecida em programação e pytest.
4. Planejar cerca de 26 sessões por grupo para detectar um efeito do tamanho observado, ou 33 para um efeito de 70% de vitórias.
5. Testar a hipótese principal de forma direta, comparando a tarefa com e sem a instrução de ler os módulos importados e rodar os testes.

## O que falta confirmar com a equipe

- De quem é a resposta de questionário que o branch atribui ao exp3 (linha 5 do formulário)? A equipe informou que essa sessão não tem resposta. Se ela for de outra pessoa do estudo, a ligação entre respostas e sessões precisa ser revista, porque a comparação inicial dos grupos depende dela.
- O notebook 03 registra que a equipe tentou formar pares pelo gráfico de radar. Isso fez parte da alocação por conveniência? O relatório precisa descrever um processo só.
- Qual é o nome exato do modelo a citar no relatório?

A alocação informada resolve parte da pendência 2 de [decisoes.md](decisoes.md), que foi mantido como estava.

## Dados e reprodução

| Arquivo | Conteúdo |
| --- | --- |
| [alocacao.csv](dados_derivados/alocacao.csv) | Condição e validade de cada sessão, sem nomes |
| [suites_entregues.csv](dados_derivados/suites_entregues.csv) | Resultado do pytest e cobertura de ramos de cada suíte como entregue |
| [testes_entregues.csv](dados_derivados/testes_entregues.csv) | Os 320 testes das dez sessões, 300 deles nas válidas, com resultado e classificação |
| [processo_sessoes.csv](dados_derivados/processo_sessoes.csv) | Fatos de cada transcrição, com a linha e o link do export |
| [estatistica_exata.py](notebooks/estatistica_exata.py) | Vitórias, p exato, intervalo e Spearman com correção de Holm |

A medição das suítes pode ser refeita em um clone que tenha os commits das branches `exp1` a `exp10`:

```sh
uv run --no-project --python 3.11 --with pytest==9.2.0 --with coverage==7.18.0 \
    python analise/scripts/medir_suites_entregues.py
```

Os notebooks 10 a 12 rodam no mesmo ambiente dos demais, descrito no [índice dos notebooks](notebooks/README.md).

*feito por IA*
