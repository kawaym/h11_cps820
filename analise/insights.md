# Insights do experimento: agente com e sem skill

Este documento reúne o que a análise do branch `analise-resultados` já mostrava e o que muda com a alocação confirmada pela equipe em 16/12/2026. Nenhum resultado novo depende de teste de mutação.

Todos os resultados são **agregados por grupo**, sem separar nem identificar participantes. Recortes com uma a três pessoas e contas que comparavam os grupos com e sem uma sessão específica foram retirados, porque mostravam ou permitiam deduzir resultados individuais.

## Em poucas linhas

- **A skill não mostrou ganho.** O grupo com skill cobriu em média 14,4% dos ramos de `h11.Connection`, e o controle, 36,3%. A diferença é compatível com o acaso (p = 0,31), a alocação foi por conveniência e os grupos já eram diferentes antes da sessão. Os dados não permitem dizer que a skill ajudou nem que atrapalhou.
- **Ler a dependência certa acompanha a cobertura.** Nas três sessões em que o agente leu `_events.py` antes do primeiro teste, a cobertura média foi de 54,5%, contra 8,9% nas outras seis. Isso aconteceu nos dois grupos e é a hipótese mais promissora para um próximo estudo.
- **Só 34 dos 300 testes entregues (11,3%) passam e verificam comportamento.**

## O que mudou na base da análise

- **Sessões válidas.** São nove: cinco com skill e quatro de controle. A equipe excluiu uma sessão com skill porque o termo de consentimento não foi assinado. Os dados dessa sessão não podem ser usados e não entram em nenhuma conta nem figura dos notebooks. Os grupos são os mesmos que o branch já usava.
- **Alocação.** Foi feita por conveniência, sem tentativa de formar pares. Quem recebeu a skill era livre para usá-la ou não.
- **Modelo.** Todas as sessões usaram o Qwen3.5:9b.
- **Resultado principal.** Passa a ser a cobertura de ramos da suíte **como entregue**, sem correção nem exclusão. A versão corrigida entra como análise de sensibilidade.
- **Unidade.** É a sessão. Os testes de uma mesma sessão saem da mesma conversa e não contam como observações separadas.

## O que o branch já mostrava

| Insight | Onde |
| --- | --- |
| As 33 falhas observadas são defeitos dos testes. Nenhuma aponta problema no h11. | [Classificação das falhas](classificacao_falhas_suites.md) |
| Ter mais testes aprovados não acompanha mais cobertura (ρ = −0,42, p = 0,26). | [Notebook 06](notebooks/06_relacoes_metricas.ipynb) |
| Dos 82 ramos, 21 não são alcançados por nenhuma suíte. | [Notebook 07](notebooks/07_cobertura_por_metodo.ipynb) |
| A média com skill é menor em cobertura de ramos e em escore de mutação, e continua menor ao retirar qualquer sessão. | [Notebook 08](notebooks/08_analise_sensibilidade.ipynb) |

## Insights novos

Cada item termina com a força da evidência. **Medido** é um fato verificável nos arquivos. **Hipótese** é uma explicação compatível com os dados, encontrada depois de vê-los.

### Comparação entre os grupos · [notebook 10](notebooks/10_alocacao_e_comparacao.ipynb)

1. **A cobertura média foi menor com skill, e a diferença é compatível com o acaso.** A sessão com skill cobre mais ramos em 5,5 dos 20 pares possíveis (empate vale meio), quando o esperado sem efeito é 10 (p = 0,31). O intervalo da diferença vai de −58,5 a +18,3 pontos. *Medido, inconclusivo.*
2. **O p abaixo de 0,05 depende dos consertos.** Na versão corrigida pelos pesquisadores o p é 0,048. Duas suítes, uma de cada grupo, não chegavam a rodar, e basta desfazer um dos dois consertos para o p voltar a passar de 0,05. Nas seis combinações de regras testadas a diferença é negativa, e só uma tem p abaixo de 0,05. *Medido.*
3. **Os grupos já eram diferentes antes da sessão.** Os quatro do controle programam há mais de cinco anos, contra um dos cinco com skill (p = 0,048). O controle também declara mais uso de pytest (p = 0,19). Isso impede atribuir a diferença só à skill. *Medido.*
4. **O uso da skill nas transcrições bate com a alocação.** Os cinco participantes com skill a acionaram, quatro deles antes do primeiro teste, e nas quatro sessões de controle a palavra nem aparece. Comparar por alocação ou por uso dá os mesmos grupos. A força da evidência varia: em parte das sessões o uso é declarado ou o texto da skill está anexado, e nas demais o indício, além da menção, é o vocabulário que ela ensina. *Medido.*
5. **O acionamento da skill não deixa rastro no export.** Onde foi possível consultar o banco local do opencode, o texto completo do `SKILL.md` aparece anexado à mensagem, sem chamada de ferramenta registrada. Isso explica por que a auditoria encontrou zero chamadas e classificou o uso como indeterminado. *Medido em parte das sessões, inferido nas demais.*
6. **A skill avaliada estava incompleta.** O `SKILL.md` manda consultar dois arquivos em `references/` que não existem em nenhuma das nove branches em análise. *Medido.*

### Processo das sessões · [notebook 11](notebooks/11_processo_das_sessoes.ipynb)

7. **Ler `_events.py` acompanha a cobertura.** As três sessões em que isso aconteceu, uma com skill e duas de controle, cobriram em média 54,5% dos ramos, contra 8,9% das outras seis. Só elas executam `send`, que depende dos eventos definidos naquele arquivo. Entre 16 fatores, a leitura é o mais associado à cobertura (ρ = +0,83, p = 0,024), mas não resiste à correção por múltiplos testes (p = 0,38). *Hipótese.*
8. **O ambiente barrou metade das tentativas de rodar os testes.** As oito sessões que tentaram toparam com pytest ausente, e só quatro contornaram. O `pyproject.toml` declara o pytest, mas nenhum arquivo diz ao agente que ele fica no `.venv` nem qual comando usar. *Medido.*
9. **A declaração final do agente não serve como medida.** Das nove sessões, três conferem com a medição, duas conferem em parte e quatro não conferem. As três que conferem rodaram pytest. *Medido.*

### Testes entregues · [notebook 12](notebooks/12_o_que_os_testes_verificam.ipynb)

10. **Quantidade de testes não indica qualidade.** O número de testes entregues não acompanha a cobertura (ρ = −0,39). O número de testes que verificam comportamento acompanha (ρ = +0,90), e também é menor com skill: 1,6 por sessão contra 6,5 (p = 0,21). *Medido.*
11. **A skill marcou mais a conversa do que o produto.** Nenhum arquivo de teste entregue traz os comentários Arrange/Act/Assert que ela ensina. O `conftest.py` que ela sugere só aparece em duas das cinco sessões com skill, e nas duas chegou a quebrar a execução. *Medido.*
12. **Os exemplos da skill podem ter ensinado testes vazios.** Os 14 testes sem corpo estão em três das cinco sessões que a acionaram, e 12 dos 23 exemplos do `SKILL.md` também não têm corpo. Com nove sessões o p é 0,17. *Hipótese.*

## Como escrever no relatório

Sugestão para o método:

> Foram dez sessões, uma por participante. Uma sessão do grupo com skill foi excluída porque o termo de consentimento não foi assinado, restando cinco com skill e quatro de controle. A alocação foi por conveniência, sem sorteio nem formação de pares, e quem recebeu a skill podia decidir se e quando usá-la. As transcrições mostram que os cinco a acionaram, um deles só depois dos primeiros testes, e que nenhum participante do controle o fez. Todas as sessões usaram o modelo Qwen3.5:9b, servido por Ollama. O desfecho é a cobertura de ramos de `h11.Connection` pela suíte como entregue. Para cada par formado por uma sessão de cada grupo, contamos qual cobriu mais ramos. O valor-p é exato: a proporção das 126 divisões possíveis das nove sessões em grupos de 5 e 4 com um placar tão desequilibrado quanto o observado (teste de Mann–Whitney). A unidade de análise é a sessão. As demais análises são exploratórias.

Sugestão para o resultado:

> O grupo com skill cobriu em média 14,4% dos ramos, e o controle, 36,3% (5,5 vitórias em 20 pares, p = 0,31, intervalo de 96,8% de confiança de −58,5 a +18,3 pontos percentuais). Com nove sessões, o resultado é inconclusivo. Como a alocação foi por conveniência e os grupos diferiam em experiência de programação, a diferença não pode ser atribuída à skill.

| Evite | Prefira |
| --- | --- |
| "A skill piorou os testes." | "Não encontramos evidência de ganho com a skill." |
| "p > 0,05, logo a skill não tem efeito." | "O estudo só conseguiria detectar diferenças muito grandes." |
| "8 de 136 testes úteis contra 26 de 164, p < 0,01." | "1,6 contra 6,5 testes úteis por sessão, p = 0,21." |
| "Ler `_events.py` aumenta a cobertura." | "As sessões em que o agente leu `_events.py` tiveram cobertura média maior, o que sugere uma hipótese a testar." |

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
- **Leitura única.** As transcrições e os testes foram codificados por IA, sem segundo avaliador. As linhas de evidência ficam nos dados internos, para conferência.
- **Respostas cortadas.** Parte das respostas do agente veio cortada, o que levou a mensagens que só pediam para continuar.
- **Ambiente.** O `.venv` mudou entre as sessões. Em algumas o pytest já estava instalado, e em outras foi preciso instalá-lo.
- **Modelo.** O nome Qwen3.5:9b foi informado pela equipe, porque os exports não o registram. Eles também não trazem a janela de contexto, e os nomes que restaram nos arquivos sugerem tamanhos diferentes: `qweb35.:256k` em um banco local do opencode e `qwen3.5:9b_128k_1` no `.env.example`.

## Para uma replicação

1. Congelar o ambiente e o modelo, com uma cópia limpa por sessão, e informar ao agente o comando para rodar os testes.
2. Entregar a skill completa e registrar o acionamento. No controle, retirá-la do repositório.
3. Sortear dentro de blocos com experiência parecida em programação e pytest.
4. Planejar cerca de 26 sessões por grupo para detectar um efeito do tamanho observado, ou 33 para um efeito de 70% de vitórias.
5. Testar a hipótese principal de forma direta, comparando a tarefa com e sem a instrução de ler os módulos importados e rodar os testes.

## O que a equipe precisa decidir

- **O destino dos dados da sessão excluída.** Sem o termo assinado, eles não podem ser usados, mas continuam no repositório: na branch da sessão, nas tabelas de caracterização, resumo e manifesto e nos textos de auditoria, decisões, diagnóstico, validação e notas. Retirá-los, inclusive do histórico, depende da equipe. O relatório deve citar só a exclusão e o motivo.
- **O destino dos dados por sessão.** Os resultados são agregados, mas os arquivos de entrada e os documentos internos de coleta continuam com uma linha ou um trecho por sessão. As versões antigas dos notebooks também continuam no histórico do git. Se o repositório for compartilhado fora da equipe, esses arquivos precisam sair antes.

A alocação e o modelo informados resolvem parte das pendências de [decisoes.md](decisoes.md), que foi mantido como estava.

## Dados e reprodução

Os CSVs abaixo têm uma linha por sessão ou por teste. São entradas internas das contas, e não resultados a publicar.

| Arquivo | Conteúdo |
| --- | --- |
| [alocacao.csv](dados_derivados/alocacao.csv) | Condição e validade de cada sessão, sem nomes |
| [suites_entregues.csv](dados_derivados/suites_entregues.csv) | Resultado do pytest e cobertura de ramos de cada suíte como entregue |
| [testes_entregues.csv](dados_derivados/testes_entregues.csv) | Os 300 testes das nove sessões, com resultado e classificação |
| [processo_sessoes.csv](dados_derivados/processo_sessoes.csv) | Fatos de cada transcrição, com a linha e o link do export |
| [estatistica_exata.py](notebooks/estatistica_exata.py) | Vitórias, p exato, intervalo e Spearman com correção de Holm |

A medição das suítes pode ser refeita em um clone que tenha os commits das nove branches em análise:

```sh
uv run --no-project --python 3.11 --with pytest==9.2.0 --with coverage==7.18.0 \
    python analise/scripts/medir_suites_entregues.py
```

Os notebooks 10 a 12 rodam no mesmo ambiente dos demais, descrito no [índice dos notebooks](notebooks/README.md).

*feito por IA*
