# Pendências antes da análise do CPS820

> **Nota da versão reunida.** Os trechos sobre a sessão excluída por falta do termo de consentimento foram retirados. As contagens gerais do texto são as da época e ainda podem incluí-la.

Para cada pendência, registrar a data, a fonte primária, a decisão dos pesquisadores e as consequências para o conjunto analítico. O [manifesto](manifesto_execucoes.csv) e a [auditoria](auditoria.md) documentam o estado atual.

## Classificação das sessões pela evidência de uso da skill

Registro da auditoria de 09/12/2026, baseado nos prompts, nos blocos `Thinking` e nas respostas do agente, complementado pela revisão do `exp10`. Para `exp7`, foi usado o export complementar `Export complementar do exp7`. A classificação descreve as evidências da sessão. A alocação experimental por participante continua pendente.

| Grupo | Branches | Critério |
| --- | --- | --- |
| 1. Ativação ou uso declarado pelo agente | `exp4` (E04) e `exp7` (E07) | O participante fez um pedido explícito. Em `exp4`, o agente declarou a ativação antes de criar os testes. Em `exp7`, atribuiu à skill a revisão dos testes iniciais, já aprovados quando o pedido foi feito. O carregamento técnico permaneceu sem confirmação. |
| 2. Menção pelo participante e uso indeterminado | `exp1` (E01), `exp8` (E08) e `exp10` (E10) | Os participantes mencionaram `@python-testing-patterns`. Os exports ficaram sem declaração de ativação ou de uso pelo agente. |
| 3. Sem indício explícito de uso | `exp2` (E02), `exp5` (E05), `exp6` (E06) e `exp9` (E09) | A revisão dos prompts e dos blocos `Thinking` ficou sem evidência de pedido ou de uso da skill. O não uso permanece indeterminado. |

As evidências e as linhas de origem constam na [auditoria](auditoria.md#revisão-dos-prompts-e-dos-blocos-thinking) e no campo `classificacao_evidencia_skill_no_export` do [manifesto](manifesto_execucoes.csv).

No `exp10`, a menção aparece no pedido de criação dos testes. A resposta seguinte atribui a construção dos testes à descrição da classe fornecida pelo participante. As ferramentas registradas escrevem os testes, procuram arquivos Python e leem `src/_connection.py`. O export ficou sem registro de leitura de `SKILL.md`, ativação da skill ou declaração de uso. A presença do arquivo da skill na branch indica disponibilidade no repositório. [Prompt e resposta do exp10](https://github.com/kawaym/h11_cps820/blob/015f3fc42b4f584b5ef4c0fb07cc28c50ee32ef0/session-394f5090-da5e-46ba-a136-eaa9ac169e89.md#L149) · [Leitura do código](https://github.com/kawaym/h11_cps820/blob/015f3fc42b4f584b5ef4c0fb07cc28c50ee32ef0/session-394f5090-da5e-46ba-a136-eaa9ac169e89.md#L372)

## Mapeamento das branches para a tabela de caracterização

A correspondência usa exclusivamente a última coluna da tabela de caracterização enviada pela equipe nesta conversa, **Ordem dos experimentos**. O valor `n` identifica a branch `expn`. O campo `linha_tabela_caracterizacao` do [manifesto](manifesto_execucoes.csv) indica a posição na tabela recebida, contando a primeira resposta como linha 1 e excluindo o cabeçalho.

| Branch | Linha da resposta |
| --- | ---: |
| `exp1` | 6 |
| `exp2` | 3 |
| `exp4` | 1 |
| `exp5` | 2 |
| `exp6` | 11 |
| `exp7` | Resposta complementar |
| `exp8` | 8 |
| `exp9` | 10 |
| `exp10` | Resposta complementar |

Na tabela recebida inicialmente, as linhas 4, 7 e 9 tinham `-` na última coluna e a linha 12 tinha o campo em branco. As respostas complementares foram vinculadas pelo valor explícito `7` ou `10` na coluna **Ordem dos experimentos**. A posição dessas duas respostas na tabela atualizada ficou sem registro. [Questionário do exp7](dados_derivados/caracterizacao_participantes.csv) · [Questionário do exp10](dados_derivados/caracterizacao_participantes.csv) · [CSV consolidado de caracterização](dados_derivados/caracterizacao_participantes.csv)

## Bloqueios para montar o conjunto analítico

| Prioridade | Pendência | Evidência ou decisão que resolve |
| --- | --- | --- |
| 1 | Identificar as sessões e quem pode entrar no estudo | Recuperar a planilha ou ficha contemporânea sessão–participante pseudonimizado–data–branch–SHA, com elegibilidade, consentimento e realização individual ou compartilhada. Manter a chave de ligação e os termos no registro privado dos pesquisadores. Reconciliar as quatro sessões exportadas de 25/11 com o relato de cinco pessoas. Identificar a natureza das sessões de 26/11, 27/11, 02/12 e 03/12, qualquer piloto, tentativa interrompida, repetição ou sessão fora do snapshot. Decidir a unidade, inclusão e eventual seleção entre repetições por critério comum documentado. |
| 2 | Confirmar alocação e exposição à skill | Recuperar exportação original do questionário, codificação aplicada, tabela de alocação, regra efetivamente usada, pares/subgrupos se existirem e alterações manuais. A equipe confirmou nesta conversa que a skill usada foi `python-testing-patterns`. Recuperar, por sessão, a configuração do agente, o caminho e o hash da cópia disponibilizada e os registros de carregamento e invocação, com credenciais suprimidas. Esclarecer como a exposição foi controlada diante da presença da skill na baseline versionada. Manter a condição atribuída distinta da adesão observada. |
| 3 | Recuperar a medição contemporânea e seu corte | Procurar, nas máquinas originais e nas exportações dos pesquisadores, `.coverage`, JSON/XML/HTML gerado pela ferramenta e a saída completa do runner. Vincular cada artefato ao SHA e ao horário de corte, lista de arquivos selecionados, comando, import efetivo, configuração e versões. Priorizar busca pelo relatório inicial e pelos dados atrás da listagem de `exp8`, verificando autoria e data antes de atribuição. Credenciar o estado de entrega para branches com commits posteriores, em particular `exp7`. |
| 4 | Confirmar o desfecho e o instrumento | Obter a versão do protocolo efetivamente entregue, a tarefa e as instruções distribuídas. Confirmar classe `Connection` versus módulo `src/_connection.py`, cobertura de ramos versus combinado, final versus ganho, regras de exclusão e baseline em cada rodada. Definir o numerador como destinos cobertos e o denominador como destinos possíveis do escopo acordado. Sem evidência contemporânea, registrar cada valor original como ausente e aprovar a definição de uma eventual medida retrospectiva antes de calculá-la. |
| 5 | Fixar a regra para resultados técnicos incompletos | Confirmar os arquivos entregues quando há variantes. Prescrever antes das comparações como tratar nomes fora da descoberta, importações incompatíveis, versões substitutas que exercitam código local, testes duplicados, falha de coleta, falhas de execução e skips. Se o dado original estiver perdido e a equipe autorizar reexecução, usar cópias isoladas de SHAs congelados, dependências fixadas, inspeção prévia e controle de subprocessos e sockets. Registrar comando, cobertura em JSON, ambiente, caminho do módulo executado, resultados do runner e denominadores. Qualquer adaptação necessária deve ter regra documentada e resultado identificado como reconstruído. |

## Pendências para descrever a execução e os entregáveis

- Obter os materiais realmente usados no treinamento e os registros de aplicação por sessão. Confirmar duração cronometrada, instrução diferencial, supervisão, uso de documentação externa, ordem das sessões, máquinas, acesso à rede, isolamento de contexto e falhas do ambiente.
- Recuperar o roteiro efetivo de registro e encerramento, as versões do agente e do modelo, backend, janela de contexto e permissões aplicadas. Usar os exports existentes como pistas para localizar a fonte original, em particular nas sessões com coexistência de interpretadores e arquivos possivelmente remanescentes de rodadas anteriores.
- Consultar enunciado, rubrica e template vigentes da disciplina antes da redação e da apresentação. Definir o pacote compartilhável após validação do uso dos dados humanos.
- Fixar o plano analítico depois de identificar a população e a medida, com o contraste descritivo previsto no protocolo e o tratamento de dados ausentes explicitado. A subdivisão por experiência, o pareamento e qualquer análise adicional dependem de documentação e justificativa do desenho efetivamente executado.
