# Validação da baseline para testes de mutação

Checagem local dos SHAs no [manifesto](manifesto_execucoes.csv), em cópias isoladas. Foram usados Python 3.11.14 e pytest 9.2.0, com a implementação local acessível como `h11` e `src`. O runner foi `python -m pytest -q -ra -p no:cacheprovider --tb=short tests`. Em `exp1` o alvo foi explicitamente `tests/teste.py`, conforme o export original, por causa do nome do arquivo.

| Execução | Checagem da suíte preservada | Baseline para mutação |
| --- | --- | --- |
| `exp1` | Aprovada no alvo verificado | Pré-requisito atendido |
| `exp2` | Falhas nos testes | Bloqueada para a suíte integral nesta configuração |
| `exp3` | Falhas nos testes | Bloqueada para a suíte integral nesta configuração |
| `exp4` | Erro de carregamento ou coleta | Bloqueada para a suíte integral nesta configuração |
| `exp5` | Erro de carregamento ou coleta | Bloqueada para a suíte integral nesta configuração |
| `exp6` | Falhas nos testes | Bloqueada para a suíte integral nesta configuração |
| `exp7` | Aprovada no alvo verificado | Pré-requisito atendido |
| `exp8` | Falhas nos testes | Bloqueada para a suíte integral nesta configuração |
| `exp9` | Aprovada no alvo verificado | Pré-requisito atendido |

## Falhas e erros por execução

### exp2

Importação inexistente de `http._events` e erro de protocolo por buffer longo.

- `tests/test_connection.py::test_send_connectionclosed_returns_none`
- `tests/test_connection.py::test_receive_data_over_default_max_size`

### exp3

Os testes coletados falharam por referência a `ProducerConsumer`, como nome indefinido ou atributo ausente do pacote.

- `tests/test_connection.py::test_buffer_oversizing_handling`
- `tests/test_connection.py::test_connection_with_initial_headers`
- `tests/test_connection.py::test_simple_request_receive`
- `tests/test_connection.py::test_partial_request_receive`
- `tests/test_connection.py::test_request_with_body_receive`
- `tests/test_connection.py::test_simple_response_send`
- `tests/test_connection.py::test_full_response_send`
- `tests/test_connection.py::test_partial_response_headers_send`
- `tests/test_connection.py::test_receive_until_completed`
- `tests/test_connection.py::test_full_request_response_flow`
- `tests/test_connection.py::test_is_reading_request_before_receive`
- `tests/test_connection.py::test_is_reading_response`
- `tests/test_connection.py::test_invalid_request_protocol`
- `tests/test_connection.py::test_incomplete_headers_error`
- `tests/test_connection.py::test_invalid_event_send`
- `tests/test_connection.py::test_chunked_transfer_encoding`
- `tests/test_connection.py::test_content_length_request`
- `tests/test_connection.py::test_server_mode_connection`
- `tests/test_connection.py::test_create_fresh_connection_after_error`
- `tests/test_connection.py::test_custom_receive_buffer_size`

### exp4

`SyntaxError` em `tests/conftest.py:30`, ao carregar a configuração de testes.

### exp5

`ModuleNotFoundError` para `_connection` ao importar `tests/test_connection.py` durante a coleta.

### exp6

Resposta informacional em estado inválido, nome `bytes_sent` indefinido e asserção de tipo incompatível com o evento retornado.

- `tests/test_connection_complete.py::TestSendResponse::test_send_100_continue`
- `tests/test_connection_complete.py::TestKeepAliveAndCycle::test_state_changes_after_request_response_cycle`
- `tests/test_connection_fixed.py::TestServerHappyPath::test_server_sends_response_to_request`

### exp8

Argumento `target` ausente em `Request` e importação de `Client`, símbolo ausente da API local.

- `tests/test_connection.py::test_keep_alive_http_10_closes`
- `tests/test_connection_examples.py::test_basic_http_client_server_cycle`
- `tests/test_connection_examples.py::test_complete_request_response_with_headers`
- `tests/test_connection_examples.py::test_receive_complete_request_as_single_chunk`

A checagem da baseline é um pré-requisito técnico. O piloto de instrumentação que executou as mutações usou um recorte de inicialização de `exp2` aprovado no código original. Os arquivos das suítes nas branches foram preservados.

As causas, as sondagens isoladas e as pistas dos exports estão no [diagnóstico das falhas](diagnostico_falhas_suites.md).
