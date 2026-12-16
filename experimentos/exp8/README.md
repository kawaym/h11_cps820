# h11 - HTTP Protocol Implementation Class

Biblioteca Python para implementar servidores e clientes conformes à RFC 7230 e RFC 7231.

## Overview (Visão Geral)

A classe `Connection` encapsula todo estado necessário para:
- Parsing de requests/responses HTTP/1.0 e HTTP/1.1
- Keep-alive e pipelining
- Protocol errors handling
- Body framing (Content-Length, Transfer-Encoding chunked)

## Quick Start (Rápido Início)

```python
from h11 import CLIENT, SERVER, Connection
from h11._events import Request, Response

# Criar conexões  
client = Connection(CLIENT)
server = Connection(SERVER)

# Simular um pedido GET
request_bytes = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
client.receive_data(request_bytes)

event = client.next_event()  # Processa e retorna Request se válido


def send_response(conn, status_code=200):
    response = Response(
        status_code=status_code,
        reason="OK",
        http_version=b"1.1",
        headers=[(b"content-type", b"text/plain")],
    )
    conn.send(response)


# Enviar uma resposta
send_response(server, 200)
```

## Core Methods (Métodos Principais)

### Public APIs:

| Méthod | Descrition | Returns |
|--------|-------------|---------|
| `receive_data(data)` | Adiciona dados recebidos ao buffer. | `None` |
| `next_event()` | Parse o próximo evento do stream HTTP. | `Event | NEED_DATA | PAUSED` |
| `send(event)` | Converte event em bytes e envia ao peer (update states). | `bytes \| None` |
| `start_next_cycle()` | Reseta conexão para novo ciclo se ambos estão em DONE. | `None` |
| `send_failed()` | Notifica falha no envio, muda estado para ERROR. | `None` |

### Properties:

- `our_role`: Papel que você joga (`CLIENT` ou `SERVER`).
- `their_role`: O papel do peer oposto.
- `our_state`: Seu state atual na máquina de estados.
- `their_state`: State do peer.
- `their_http_version`: HTTP versão detectada no request do peer.
- `trailing_data`: `(bytes, bool)` dos dados não-processados.
- `states`: Dict com os states de ambos os lados.

### Events (eventos):

- `ConnectionClosed` → Fechar a conexão.
- `Request`, `Response`: eventos completos de line+headers+.
- `Data`, `EndOfMessage` → Eventos no stream do body.

## Testing Guide (Guia de Testes)

Test cases estão nos arquivos abaixo:

- `tests/test_connection.py` → Unit tests completos para init, buffer, estado e keep-alive.
- `tests/test_connection_examples.py` → Exemplos práticos em produção.

### Rodar Testes:

```bash
# Todos os testes
pytest tests/ -v

# Com cobertura (instale pytest-cov se necessário)
pip install pytest-cov
pytest --cov=h11 tests/ --cov-report=html

# Filtrar tipos de teste
pytest -m "not slow"  # Ignora @pytest.mark.slow
```

## RFC Compliance Notes (Notas de Conformidade RFC)

- **HTTP/1.0**: Fechar conexão após resposta a menos que haja `Connection: keep-alive`.
- **HTTP/1.1**: Default é keep-alive; desabilita-se com `Connection: close`.
- **Pipelining**: Suporte limitado por ordem HTTP 1.1 padrão.
- **Body Framing**: Seletivo automaticamente entre Content-Length, Transfer-Encoding chunked, e http/1.0 empty.

## Error Handling (Tratamento de Erros)

- `RemoteProtocolError`: O peer se comportou mal - loggue e feche a conexão.
- `LocalProtocolError`: Você está fazendo algo inválido pelo protocolo - debug necessário.

```python
try:
    event = server.next_event()
except RemoteProtocolError as exc:
    print(f"Protocolo remoto mal-comportado: {exc}")
    # Envie ConnectionClosed ou 4xx/5xx como apropriado
```

## Keep-Alive / Connection Lifecycle (Ciclo de Vida Conexão)

```python
# Ciclo básico request+response
while True:
    socket_data = socket.recv(65536)
    server.receive_data(socket_data)
    
    while event := server.next_event():
        if type(event).__name__ == "Request":
            process_request(event)  # Enviar response adequado
    
    # Prepare para o próximo ciclo (keep-alive se apropriado)
    server.start_next_cycle()
```

## Examples (Exemplos)

Veja `tests/test_connection_examples.py` para exemplos completos:
- `test_basic_http_client_server_cycle()` → Ciclo request-response
- `example_web_server_using_h11()` → Servidor usando Connection
- `example_client_using_h11()` → Cliente fazendo requisição HTTP

## Installation (Instalação)

```bash
# pip é o instalador padrão do Python 3.x
pip install h11


# Testar instalação e rodar testes básicos
python -c "import h11; print(h11.__version__)"
pytest tests/test_connection.py::test_connection_init_client -v
```

## API Reference (Referência API)

### Connection Class Hierarchy:

- `h11.Connection.__init__(our_role, max_incomplete_event_size=None)`
  - Inicializa conexão com state machine interno.
  - Validará que `our_role` está em `(CLIENT, SERVER)`.

- `.our_role` | `.their_role`: Constantes `CLIENT` or `SERVER`.

- `.start_next_cycle()`: Reseta estados para DONE → IDLE se ambos OK.

- `._process_event(role, event)`: Interna, não usar diretamente.

### State Machine States (Estados da Machina de Estados):

- `IDLE`, `SEND_BODY_100_CONTINUE`, `DONE`, `ERROR`
- Client vs Server states diferem por RFC.

## License & Credits (Licença e Créditos)

Este repositorio é uma implementação educativa/contribuição ao h11 da python-hyper.

## Contributing (Contribuindo)

Para contribuir:
1. Crie PRs com novos tests para cada mudança.
2. Mantenha cobertura de 80%+.
3. Adicione docstrings claras e exemplos.

Rodar testes antes de commit:
```bash
pytest tests/ -v --cov=h11 --cov-fail-under=80
```
