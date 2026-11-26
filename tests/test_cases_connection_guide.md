# Guia Completo de Casos de Teste para a Classe Connection do h11

## Visão Geral

Este documento serve como catálogo completo de casos de teste para a classe `Connection` da biblioteca h11. Cada caso é descrito com:
- **Nome**: Identificador único curto
- **Descrição**: O que está sendo testado
- **Entrada**: Dados/funções/inputs necessários
- **Saída Esperada**: Comportamento esperado

---

## 📋 Categoria: Casos Básicos (Happy Path)

### 1. `init_client_idles`
**Descrição:** Inicializa Connection como cliente no estado IDLE  
**Entrada:** `Connection(CLIENT)`  
**Saída Esperada:** 
- `conn.our_role == CLIENT`
- `conn.their_role == SERVER`
- `conn.states[CLIENT] == IDLE`

---

### 2. `init_server_idles`
**Descrição:** Inicializa Connection como servidor no estado IDLE  
**Entrada:** `Connection(SERVER)`  
**Saída Esperada:** 
- `conn.our_role == SERVER`
- `conn.their_role == CLIENT`
- `conn.states[SERVER] == IDLE`

---

### 3. `default_buffer_size_set`
**Descrição:** Verifica que o max_incomplete_event_size é inicializado  
**Entrada:** `Connection(CLIENT)` ou `Connection(SERVER)`  
**Saída Esperada:** 
- Atributo `_max_incomplete_event_size` existe no objeto
- Valor default: 16 * 1024 bytes

---

### 4. `send_response_200_ok`
**Descrição:** Envia resposta HTTP 200 OK  
**Entrada:** 
- `Connection(SERVER)`
- `Response(status_code=200, headers=[...])`
**Saída Esperada:**
- Retorna bytes-like object com tamanho > 0
- Bytes contêm "HTTP/1.1" e "200 OK"

---

### 5. `send_response_404_not_found`
**Descrição:** Envia resposta HTTP 404 Not Found  
**Entrada:** 
- `Connection(SERVER)`
- `Response(status_code=404, headers=[...])`
**Saída Esperada:**
- Retorna bytes > 0
- Bytes contêm "404"

---

### 6. `send_response_302_redirect`
**Descrição:** Envia resposta HTTP 302 Redirect  
**Entrada:** 
- `Connection(SERVER)`
- `Response(status_code=302, headers=[(b"Location", b"/new-url")])`
**Saída Esperada:**
- Retorna bytes > 0
- Bytes contêm "302" e "Location: /new-url"

---

### 7. `receive_empty_body_http11`
**Descrição:** Recebe request body vazio em HTTP/1.1  
**Entrada:** 
- `Connection(CLIENT)`
- Request com Content-Length: 0
- Corpo vazio
**Saída Esperada:**
- Evento EndOfMessage retornado de next_event()

---

### 8. `receive_connection_closed_after_response`
**Descrição:** Recebe ConnectionClosed após resposta  
**Entrada:** 
- Servidor completa request/response cycle
- Socket envia EOF (b"")
**Saída Esperada:**
- Event retornado por next_event() é ConnectionClosed

---

### 9. `send_request_get_response`
**Descrição:** Cliente envia request e recebe resposta  
**Entrada:** 
- Connection como CLIENT
- Envia request bytes via socket
- Recebe response bytes via socket
**Saída Esperada:**
- next_event() retorna Response
- Conn.our_state == SEND_RESPONSE (ou similar)

---

## ⚡ Categoria: Casos de Estresse

### 10. `large_request_headers`
**Descrição:** Request com headers grandes  
**Entrada:** 
- Request com Content-Length muito grande (> max_incomplete_event_size)
- Headers contendo muitas linhas
**Saída Esperada:**
- next_event() levanta RemoteProtocolError ou buffer overflow

---

### 11. `many_consecutive_requests`
**Descrição:** Pipelining de muitos requests  
**Entrada:** 
- Pipeline com >10 requests consecutivos sem keep-alive desabilitado
**Saída Esperada:**
- Cada request gera resposta correta
- Estado volta a IDLE entre ciclos

---

### 12. `rapid_send_recv_loop`
**Descrição:** Envio/recepção muito rápido (stress)  
**Entrada:** 
- Loop de >100 ciclos send/recv em <1 segundo
- Dados pequenos em cada iteração
**Saída Esperada:**
- Sem deadlocks
- Estados consistentes

---

### 13. `large_chunked_body_stream`
**Descrição:** Body chunked transferência de muito tamanho  
**Entrada:** 
- Transfer-Encoding: chunked
- Body grande (>64KB) em chunks pequenos (64 bytes c/u)
**Saída Esperada:**
- Chunks processados corretamente
- EndOfMessage no final

---

### 14. `many_concurrent_connections`
**Descrição:** Muitos connections concorrentes  
**Entrada:** 
- >50 threads, cada um com sua Connection
- Cada conexão processando request/response
**Saída Esperada:**
- Sem race conditions aparentes
- Estados consistentes por thread

---

## 🔧 Categoria: Edge Cases

### 15. `partial_request_headers`
**Descrição:** Headers incompletos no buffer  
**Entrada:** 
- Dados insuficientes para completar headers de request
- Buffer parcial de linhas de header
**Saída Esperada:**
- next_event() retorna NEED_DATA
- Request reconhecido quando completo

---

### 16. `unexpected_data_between_responses`
**Descrição:** Dados inesperados entre respostas  
**Entrada:** 
- Após um Response no estado DONE
- Server envia dados do corpo antes de conexão fechar
**Saída Esperada:**
- next_event() retorna PAUSED ou próximo Request

---

### 17. `expect_100_continue_proper`
**Descrição:** Expect: 100-continue headers  
**Entrada:** 
- Request com header "Expect: 100-continue"
- Servidor responde Informação Response primeiro (100 Continue)
- Depois resposta final
**Saída Esperada:**
- Connection envia InformationalResponse(100)
- Estado muda para SEND_RESPONSE após isso

---

### 18. `multiple_host_headers`
**Descrição:** Múltiplos Host headers  
**Entrada:** 
- Request com vários "Host: ..." headers (malformado)
**Saída Esperada:**
- Server levanta LocalProtocolError ao processar request

---

### 19. `missing_host_header_http11`
**Descrição:** Sem header Host em HTTP/1.1  
**Entrada:** 
- Request HTTP/1.1 sem header "Host"
**Saída Esperada:**
- Server levanta LocalProtocolError (RFC violation)

---

### 20. `invalid_http_version`
**Descrição:** Versão HTTP inválida  
**Entrada:** 
- Request com http_version="1.0" ou inválido
- Headers incompatíveis
**Saída Esperada:**
- Tratado corretamente (fallbacks para versão inferior)

---

### 21. `connection_close_header_present`
**Descrição:** Header Connection: close presente  
**Entrada:** 
- Request/Response com "Connection: close" header
**Saída Esperada:**
- Estado muda para MUST_CLOSE após ciclo completo
- start_next_cycle() levanta LocalProtocolError

---

### 22. `expect_header_without_body`
**Descrição:** Expect header em request sem body  
**Entrada:** 
- GET request com "Expect: ..." header (raro)
**Saída Esperada:**
- Tratado, mas Expect só faz sentido para POST/PUT/etc

---

## 🚨 Categoria: Situações de Erro (Error Handling)

### 23. `send_response_when_done`
**Descrição:** Tenta enviar response quando já está DONE  
**Entrada:** 
- Conn.our_state == DONE
- conn.send(Response(200)) chamado
**Saída Esperada:**
- LocalProtocolError: "Can't send data when our state is ERROR"

Na verdade, estado deve ser MUST_CLOSE primeiro. Ajustar caso conforme necessidade...

---

### 24. `send_request_in_wrong_state`
**Descrição:** Cliente envia Request no estado errado  
**Entrada:** 
- Connection(CLIENT) e estado != IDLE
- conn.send(Request(...)) chamado
**Saída Esperada:**
- LocalProtocolError: "can't handle event type Request when role=CLIENT and state={STATE}"

---

### 25. `response_after_connection_closed`
**Descrição:** Responder após conexão fechada  
**Entrada:** 
- next_event() retorna ConnectionClosed
- conn.send(Response(...)) chamado a seguir
**Saída Esperada:**
- LocalProtocolError (ou estado ERROR)

---

### 26. `receive_data_after_eof`
**Descrição:** Receber dados após EOF no socket  
**Entrada:** 
- conn.receive_data(b"") chamou antes (EOF)
- conn.receive_data(ANY_DATA > b"") chamado a seguir
**Saída Esperada:**
- RuntimeError: "received close, then received more data?"

---

### 27. `receive_buffer_exceeds_max_size`
**Descrição:** Buffer de recepção excede max size  
**Entrada:** 
- Dados recebidos > max_incomplete_event_size buffer
**Saída Esperada:**
- RemoteProtocolError no next_event() com hint do status 431

---

### 28. `peer_closes_before_body_complete`
**Descrição:** Peer fecha conexão antes body completo  
**Entrada:** 
- Server envia response com body grande
- Client fecha socket (b"") sem terminar body
**Saída Esperada:**
- LocalProtocolError ou RemoteProtocolError dependendo de quem abriu erro

---

### 29. `send_invalid_request_method`
**Descrição:** Enviar request com método HTTP inválido  
**Entrada:** 
- Request.method = b"INVALIDMETHOD" (não está em RFC)
**Saída Esperada:**
- next_event() processa como LocalProtocolError ou valida conforme RFC

---

### 30. `send_request_missing_target`
**Descrição:** Request sem target  
**Entrada:** 
- Request com target=None ou vazio incorretamente formatado
**Saída Esperada:**
- Validation error ao criar/acceptar request

---

## 🔄 Categoria: Protocol Transitions & State Machine

### 31. `start_next_cycle_idle`
**Descrição:** start_next_cycle chamado no estado IDLE  
**Entrada:** 
- Conexão em estado IDLE/IDLE (ambos)
- conn.start_next_cycle() chamado
**Saída Esperada:**
- LocalProtocolError: "not in a reusable state"

---

### 32. `start_next_cycle_done_done`
**Descrição:** start_next_cycle quando ambos no estado DONE  
**Entrada:** 
- Cliente e Servidor em estado DONE/DONE
- conn.start_next_cycle() chamado
**Saída Esperada:**
- Estados mudam para IDLE/IDLE
- Client/Servidor resetados

---

### 33. `mismatches_between_client_server_states`
**Descrição:** States client/server não alinhados após operação  
**Entrada:** 
- Após qualquer operação de send/receive
- Verificação que states correspondem a máquina de estado válida
**Saída Esperada:**
- States válidos e consistentes com RFC 7230

---

### 34. `handle_uptimegrade_upgrade_flow`
**Descrição:** Flow completo de upgrade protocolo (WebSocket)  
**Entrada:** 
- Client envia request com "Upgrade: websocket" header
- Server responde InformationalResponse(101 Switching Protocols)
**Saída Esperada:**
- Client.our_state == SWITCHED_PROTOCOL
- Protocol switching bem sucedido

---

### 35. `handle_switch_connect_flow`
**Descrição:** Flow de CONNECT handshake (tunnel TLS)  
**Entrada:** 
- Request com method=b"CONNECT"
- Response 200 OK no tunel
**Saída Esperada:**
- Estados mudam para SWITCHED_PROTOCOL
- Tunel pronto para proxy/SSL

---

### 36. `handle_might_switch_protocol_flow`
**Descrição:** Transition do estado MIGHT_SWITCH_PROTOCOL  
**Entrada:** 
- Client envia request com_upgrade ou connect headers
**Saída Esperada:**
- Estado muda de IDLE -> SEND_BODY -> DONE -> MIGHT_SWITCH_PROTOCOL (se apropriado)

---

## 🧹 Categoria: Cleanup & Resource Management

### 37. `connection_errored_state`
**Descrição:** Verifica estado ERROR após erro  
**Entrada:** 
- LocalProtocolError ou RemoteProtocolError levantado
- conn._process_error() chamado
**Saída Esperada:**
- Conn.our_state changed to ERROR
- subsequent operations fail gracefully

---

### 38. `send_failed_sets_error`
**Descrição:** Método send_failed atualiza estado interno  
**Entrada:** 
- Tenta enviar bytes mas falha (socket error)
- conn.send_failed() chamado
**Saída Esperada:**
- Conn.our_state == ERROR
- subsequent sends fail

---

### 39. `close_connection_properly`
**Descrição:** Fechar conexão adequadamente  
**Entrada:** 
- Conexão completamente processada (DONE)
- next_event() retorna ConnectionClosed
**Saída Esperada:**
- Estado muda para CLOSED
- subsequent calls retornam ConnectionClosed

---

## 📝 Categoria: Documentation & Edge Behaviors

### 40. `trailing_data_empty_after_init`
**Descrição:** trailing_data é vazio após inicialização  
**Entrada:** 
- Connection recém inicializada
- conn.trailing_data acessado
**Saída Esperada:**
- trailing_data[0] == b""
- trailing_data[1] == False (não há EOF)

---

### 41. `trailing_data_with_unprocessed_data`
**Descrição:** trailing_data com dados não processados  
**Entrada:** 
- Dados no buffer mas parser não completou evento
**Saída Esperada:**
- trailing_data[0] contém bytes não processados do evento incompleto
- trailing_data[1] == False

---

### 42. `trailing_data_after_eof`
**Descrição:** trailing_data após EOF no socket  
**Entrada:** 
- Socket envia mais uma vez b"" (EOF)
- next_event() foi chamado
**Saída Esperado:**
- trailing_data[1] == True indicando EOF
- subsequent receive_data chamados levaram RuntimeError

---

### 43. `need_data_when_buffer_not_exhausted`
**Descrição:** next_event retorna NEED_DATA  
**Entrada:** 
- Parser não completa evento completo no buffer
- Dados suficientes para continuar mas parser precisa
**Saída Esperado:**
- next_event() retorna NEED_DATA sentinel object

---

### 44. `paused_when_peer_done`
**Descrição:** next_event retorna PAUSED  
**Entrada:** 
- Conn.their_state == DONE
- Buffer não está vazio mas não há eventos processáveis
**Saída Esperado:**
- next_event() retorna PAUSED sentinel object

---

### 45. `paused_after_protocol_switch_complete`
**Descrição:** PAUSED quando protocolo switched  
**Entrada:** 
- Após protocol switching (upgrade)
- Dados em buffer mas protocolo mudado
**Saída Esperado:**
- next_event() retorna PAUSED com trailing_data para inspecionar

---

### 46. `http_version_propagation_from_peer`
**Descrição:** their_http_version é setada corretamente  
**Entrada:** 
- Peer envia request/ response com http_version header
- Conn recebe e processa
**Saída Esperado:**
- Conn.their_http_version == peer's HTTP version string (b"1.0", b"1.1")

---

### 47. `request_method_tracking`
**Descrição:** _request_method é trackeado corretamente  
**Entrada:** 
- Request processado
- conn._process_event chamado
**Saída Esperado:**
- Conn._request_method == request.method do evento processado
- Usado em frame selection

---

### 48. `keep_alive_flag_properly_set`
**Descrição:** keep_alive estado muda após disable  
**Entrada:** 
- Event com "Connection: close" header processado
- keep_alive flag seta para False
**Saída Esperado:**
- conn.keep_alive == False no estado interno
- Estado muda para MUST_CLOSE quando apropriado

---

### 49. `client_wait_for_100_continue_state`
**Descrição:** Client.wait_for_100_continue flag  
**Entrada:** 
- Request com Expect: 100-continue header processado
- Server retorna InformationalResponse(100)
- Client envia corpo
**Saída Esperado:**
- Client._cstate.update para resetar flag wait_for_100_continue após info response

---

### 50. `body_framing_auto_selected`
**Descrição:** Auto-seleção de body framing correto  
**Entrada:** 
- Response sem Content-Length nem Transfer-Encoding
- HTTP version do peer conhecido (their_http_version)
**Saída Esperado:**
- Client recebe automaticamente "http/1.0" frame (sem headers de body)
- Se peer é HTTP/1.1, usa auto-chunked quando apropriado

---

## 🧪 Métodos Auxiliares de Teste

### Utilitários para testes:

```python
def make_http_request(method, target, headers, http_version=b"1.1"):
    """Helper para criar Request bytes string."""
    return f"{method} {target} HTTP/{http_version.decode()}"


def parse_headers(headers_string):
    """Parse string de http headers em lista de tuples."""
    lines = headers_string.strip().split("\r\n")
    
    def _lines():
        for line in lines:
            name, value = line.split(":", 1) if ":" in line else (b"name", b"")
            yield name.strip(), value.strip()
    return list(_lines())
```

---

## 📊 Matriz de Teste Recomendada

Crie scripts em `tests/test_connection_complete.py` que cubram:

| Categoria | Necessidade Mínima | Suficiente? |
|-----------|------------------|-------------|
| Basicos | 70-80% dos casos | Não (cobre happy path) |
| Edge Cases | 50%+ dos casos | Sim |
| Error Handling | 40%+ + todos os erros principais | Sim, para errors de protocolo |

---

## 🚀 Próximos Passos - Implementação

1. **Crie arquivo** `tests/test_connection_complete.py` com todos esses casos
2. **Priorize:** Edge cases + Error handling primeiro (mais crítico)
3. **Use parametrização** (@pytest.mark.parametrize) para variáveis comuns
4. **Adicione fixtures** para setup de sockets e connections

---

## 📌 Exemplo de Fixture para Reuso:

```python
@pytest.fixture
def client_connection():
    return Connection(CLIENT)


@pytest.fixture
def server_connection():
    return Connection(SERVER)


@pytest.fixture  
def sample_request(method=b"GET", target=b"/test"):
    return Request(
        method=method,
        headers=[(b"Host", b"example.com")],
        target=target,
        http_version=b"1.1"
    )
```

---

## ✅ Conclusão

Use este documento como checklist quando criar/validar novos casos de teste para o módulo Connection. Cada caso deve testar um aspecto específico do protocolo HTTP 1.1 conforme RFC 7230/7231.
