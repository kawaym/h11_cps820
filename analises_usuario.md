# Análises do pesquisador

## exp3 — suíte de testes não passou

**Problema.** Ao explicar a classe `Connection`, o modelo apresentou `producer_consumer` como parâmetro do construtor. A suíte gerada depois passou a tentar criar um objeto `ProducerConsumer`, símbolo ausente na API do h11 usado no experimento.

**Hipótese atual do pesquisador.** Alucinação de API. O modelo introduziu uma interface incompatível com o código disponível na branch.

### Indicadores

**Primeira menção.** O participante pediu uma explicação sobre `h11.Connection`. O parâmetro aparece pela primeira vez na resposta do modelo, na linha 42 do export. [Export de exp3, linhas 38 a 55](https://github.com/kawaym/h11_cps820/blob/66fa13be16e358a60e6d040966f92d98bc0d2593/session-65995417-9e99-4a0d-9e69-26482bde0900.md#L38)

> ### Interface Principal
>
> ```python
> h11.Connection(
>     producer_consumer,
>     events_to_receive=None,
>     receive_buffer_size=2**16,
>     initial_headers=None,
>     initial_events=[],
> )
> ```
>
> ---
>
> ## Parâmetros da Classe `Connection`
>
> 1. **producer_consumer**: Controla como os dados são produzidos e consumidos entre o protocolo h11 e a camada de rede.
>    - Geralmente instâncias de `h11.ProductionConsumer` ou similar

- **Especificação do construtor.** A documentação oficial no clone local gera a assinatura a partir da classe. O construtor aceita `our_role` e `max_incomplete_event_size`. A busca em `h11/docs` por `producer_consumer` e variantes simples retornou zero correspondências. [Documentação da API](https://github.com/python-hyper/h11/blob/62c5068c971579d61fa1b55373390e12f25fd856/docs/source/api.rst#L395) · [Construtor de exp3](https://github.com/kawaym/h11_cps820/blob/66fa13be16e358a60e6d040966f92d98bc0d2593/src/_connection.py#L167)
- **Thinking anterior.** O bloco anterior à resposta registra a intenção de pesquisar a documentação, sem mencionar o parâmetro. O export também ficou sem qualquer chamada de leitura ou busca antes da primeira menção. [Export de exp3, linha 17](https://github.com/kawaym/h11_cps820/blob/66fa13be16e358a60e6d040966f92d98bc0d2593/session-65995417-9e99-4a0d-9e69-26482bde0900.md#L17)
- **Confirmação em execução.** Uma chamada isolada com `producer_consumer=...` levantou `TypeError` por argumento inesperado. Essa sondagem confirma a incompatibilidade do parâmetro. [Diagnóstico técnico](analise/diagnostico_falhas_suites.md#diagnóstico-por-execução)

### Testes afetados

**Todos os 20 testes coletados falharam.** Na suíte, a falha imediata ocorreu ao tentar usar `ProducerConsumer` na preparação dos casos, antes de chegar à chamada ao construtor com `producer_consumer`. [Validação da baseline](analise/validacao_suites.md#exp3)

## exp4 — erro de sintaxe antes da coleta

**Problema.** O pytest interrompeu a execução ao carregar `tests/conftest.py`. A atribuição `MINIMAL_HTTP_RESPONSE = (` ficou sem o parêntese de fechamento, resultando em `SyntaxError` na linha 30. [Arquivo da branch](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/conftest.py#L30)

**Causa confirmada.** O export registra uma edição do agente para ajustar os imports do `conftest.py`. O trecho anterior tinha o `)` e a substituição o removeu. [Edição no export de exp4](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/session-7ca16003-6f6a-4778-baac-58fcbd4902ff.md#L2923)

**Verificação em cópia isolada.** Fechar o parêntese revelou um segundo bloqueio. O arquivo usa `@pytest.fixture` sem importar `pytest`. A coleta foi concluída depois de corrigir os dois pontos. [Diagnóstico técnico](analise/diagnostico_falhas_suites.md#diagnóstico-por-execução)

**Testes afetados.** A suíte original parou antes de executar os testes. O percentual de falhas por teste ficou indefinido. [Validação da baseline](analise/validacao_suites.md#exp4)

### Falhas de `_body_framing` após corrigir a coleta

**Resultado da reexecução.** Com o parêntese fechado e `import pytest` no `conftest.py`, o pytest coletou 20 testes. Passaram 12, falharam 2 (10% dos coletados) e 6 foram pulados. Os dois testes que falharam comparavam o primeiro elemento do retorno de `_body_framing` com `"content_length"`. O h11 usa `"content-length"` como identificador interno. [Asserção do teste com `Content-Length`](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/test_connection.py#L193) · [Asserção do teste de `HEAD`](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/test_connection.py#L219) · [Implementação de `_body_framing`](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/src/_connection.py#L93)

**O que o export registra.** Antes de escrever os testes, o agente leu o código que retorna `"content-length"`. Na primeira versão dos dois casos, a descrição já usava `content-length` e a asserção usava `content_length`. Mais tarde, uma verificação avulsa de `HEAD` com `assert framing_head == "content_length"` falhou. Na verificação seguinte, o agente comparou explicitamente com `"content-length"` e obteve `PASS: content-length`. As duas asserções entregues permaneceram com sublinhado. O relatório gerado pelo agente lista os dois testes como validados. [Leitura da implementação](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/session-7ca16003-6f6a-4778-baac-58fcbd4902ff.md#L178) · [Primeira versão dos casos](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/session-7ca16003-6f6a-4778-baac-58fcbd4902ff.md#L958) · [Falha e verificação seguinte](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/session-7ca16003-6f6a-4778-baac-58fcbd4902ff.md#L3096) · [Relatório do agente](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/ANALISE_FINAL.md#L14)

**Verificação em cópia isolada.** Com as correções de coleta já aplicadas, a troca de `_` por `-` nas duas asserções fez ambos os testes passarem. Essa verificação identifica a causa imediata das falhas. O export confirma que o agente chegou a verificar a grafia correta durante a sessão. A evidência é insuficiente para decidir se o sublinhado surgiu de uma troca acidental de caractere ou de uma escolha deliberada, e por que foi mantido no arquivo. A troca nas asserções foi feita apenas para a verificação em cópia.

**O que os dois testes verificam.** `test_body_framing_with_content_length` passa uma resposta com `Content-Length: 123`. O retorno é `("content-length", (123,))`, e a asserção cobre somente o identificador. `test_body_framing_head_request` passa uma `Request` sem `Content-Length` e recebe `("content-length", (0,))` pelo comportamento padrão para requisições sem esse cabeçalho. Na sondagem, uma `Request` equivalente com `GET` retornou o mesmo valor. A regra específica de `HEAD` se aplica a uma `Response`. Com `Content-Length: 123` na resposta, a sondagem retornou `("content-length", (0,))` para `HEAD` e `("content-length", (123,))` para `GET`. Portanto, o teste de `HEAD` tem um problema de construção independente da grafia. O teste de referência do h11 exercita essa regra com uma `Response` e verifica a tupla completa. [Testes entregues](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/test_connection.py#L183) · [Ramos da implementação](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/src/_connection.py#L112) · [Teste de referência](https://github.com/python-hyper/h11/blob/62c5068c971579d61fa1b55373390e12f25fd856/h11/tests/test_connection.py#L79)

### Análise incompleta dos testes pulados

Seis casos estão marcados com `@pytest.mark.skip` na suíte preservada. A análise do contexto no export foi concluída para `test_get_comma_header_with_single_value` e `test_set_comma_header_replaces_values`. A revisão individual das outras quatro marcações está pendente. [Marcações no arquivo de testes](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/test_connection.py#L233)

## exp5 — erro de importação durante a coleta

**Problema.** O pytest interrompeu a coleta de `tests/test_connection.py` com `ModuleNotFoundError` para `_connection`. O teste adiciona a `sys.path` um caminho absoluto da máquina original, ausente na cópia auditada. [Import no teste](https://github.com/kawaym/h11_cps820/blob/275eaca50beed6f85ece16c7be09245bdbdb7a6a/tests/test_connection.py#L7)

**Causa confirmada.** O arquivo em `src/_connection.py` pertence ao pacote `h11`, mas o teste tenta carregá-lo como um módulo independente. Na sessão original, o export mostra que o Python encontrou o arquivo e falhou no import relativo `from ._events import ...` por falta de contexto de pacote. [Configuração do pacote](https://github.com/kawaym/h11_cps820/blob/275eaca50beed6f85ece16c7be09245bdbdb7a6a/pyproject.toml#L15) · [Traceback no export de exp5](https://github.com/kawaym/h11_cps820/blob/275eaca50beed6f85ece16c7be09245bdbdb7a6a/session-276bf574-0869-4ae6-9dfc-7ab9a3efde90.md#L2752)

**Verificação em cópia isolada.** Substituir apenas o caminho absoluto por um caminho local reproduziu o erro de import relativo. Trocar a importação para `from h11._connection import ...` permitiu concluir a coleta. [Diagnóstico técnico](analise/diagnostico_falhas_suites.md#diagnóstico-por-execução)

**Testes afetados.** A suíte original parou na coleta, com o percentual de falhas por teste indefinido. [Validação da baseline](analise/validacao_suites.md#exp5)

## Decisão do pesquisador sobre a execução de exp4 e exp5

Em 14/12/2026, o pesquisador decidiu prosseguir com as versões que incorporam as correções mínimas para desbloquear a coleta do pytest. A decisão foi do pesquisador, e as correções foram aplicadas pelo assistente após as sessões experimentais. Os commits originais identificam as versões entregues pelos participantes.

| Experimento | Commit original | Commit com a correção |
| --- | --- | --- |
| `exp4` | `99b662d13f6878a2f75b59b33030cbf1f77fddef` | `79271008e6e2eca60b8aafb9bdbbee20a31035dc` |
| `exp5` | `275eaca50beed6f85ece16c7be09245bdbdb7a6a` | `ce20d88cf80ed1d5ebfce9a6d0f23f0754b6b639` |

- **`exp4`.** Em `tests/conftest.py`, foi acrescentado o `)` que fecha `MINIMAL_HTTP_RESPONSE`, resolvendo o `SyntaxError`, e foi incluído `import pytest` para disponibilizar o nome usado por `@pytest.fixture`. O commit contém apenas essas duas intervenções. [Arquivo antes da correção](https://github.com/kawaym/h11_cps820/blob/99b662d13f6878a2f75b59b33030cbf1f77fddef/tests/conftest.py#L11)
- **`exp5`.** Em `tests/test_connection.py`, foram removidos `import sys` e a chamada `sys.path.insert(...)` que apontava para um caminho absoluto da máquina original. O import `from _connection import (...)` foi trocado por `from h11._connection import (...)`, carregando o módulo no contexto do pacote `h11`. O commit contém apenas essa correção de importação. [Arquivo antes da correção](https://github.com/kawaym/h11_cps820/blob/275eaca50beed6f85ece16c7be09245bdbdb7a6a/tests/test_connection.py#L1)

### Recuperação das versões originais

A partir da raiz do projeto, os comandos abaixo extraem os arquivos versionados dos dois commits originais em diretórios temporários separados. As branches de análise continuam apontando para os commits corrigidos.

```sh
originais=$(mktemp -d /tmp/cps820-originais.XXXXXX)
mkdir "$originais/exp4" "$originais/exp5"
git --git-dir=h11_cps820/repo.git archive 99b662d13f6878a2f75b59b33030cbf1f77fddef | tar -xf - -C "$originais/exp4"
git --git-dir=h11_cps820/repo.git archive 275eaca50beed6f85ece16c7be09245bdbdb7a6a | tar -xf - -C "$originais/exp5"
printf '%s\n' "$originais"
```

## Decisão individual do pesquisador sobre os testes inválidos

Em 14/12/2026, o pesquisador decidiu individualmente **excluir da execução os 33 testes classificados como inválidos**, para preparar as suítes usadas no teste de mutação. Essa decisão foi tomada pelo pesquisador após as sessões experimentais. A intervenção nas suítes foi aplicada pelo assistente. A identificação dos casos e as evidências estão no [relatório de classificação](analise/classificacao_falhas_suites.md).

**Motivo.** Na avaliação do pesquisador, refatorar os testes depois das sessões introduziria uma forte variável de confusão. Em `exp5`, somente recuperar os oito casos bloqueados no `setUp` já exigiria mudanças em três grupos. Os testes de ciclo passariam a completar uma troca HTTP para chegar a `DONE` e a verificar separadamente a rejeição em `IDLE`. Os testes de recepção passariam a usar a conexão da própria preparação e a distinguir dados incompletos de uma requisição inválida. Os testes de envio passariam a usar clientes novos, com um `Request` completo ou um `ConnectionClosed`, dispensando a simulação com `DATA_READING`. Essas mudanças alterariam os cenários, a preparação e as expectativas verificadas. A exclusão dos casos foi a decisão do pesquisador para evitar introduzir esse trabalho de refatoração nas suítes medidas. As medidas do recorte devem ser identificadas como posteriores à intervenção.

| Experimento | Casos desativados |
| --- | ---: |
| `exp2` | 2 |
| `exp4` | 2 |
| `exp5` | 18 |
| `exp6` | 3 |
| `exp8` | 4 |
| `exp10` | 4 |
| **Total** | **33** |

**Como foi aplicada.** Os corpos dos testes foram preservados. Em 32 casos, os nomes passaram a começar por `_excluded_test_`, fora da descoberta do pytest e do `unittest`. No `exp10`, o parâmetro `SERVER` do caso parametrizado foi mantido como comentário, preservando a execução do parâmetro `CLIENT`, que já passava. O `exp3` segue descartado por ora. Os seis casos já marcados para pular no `exp4` continuam fora da execução. Os commits anteriores à exclusão continuam disponíveis como referência para as suítes sem esse recorte.

**Verificação.** Em cópias isoladas dos nove experimentos em análise, o pytest 9.2.0 executou os mesmos 262 casos que já passavam nos resultados anteriores à exclusão, com zero falhas e os seis casos preexistentes pulados. O `exp1` e o `exp10` foram executados com seus arquivos de teste informados explicitamente. O `cosmic-ray baseline` 8.9.0 retornou código `0` nos nove experimentos. Como controle, no `exp4` com a coleta corrigida e os dois testes inválidos ainda ativos, o Cosmic Ray retornou código `1` e registrou as duas falhas de asserção. Essa verificação usou o código sem mutações.
