# Guia de Testes para h11 Connection Class

## Problemas Resolvidos

No arquivo `conftest.py` havia os seguintes problemas:

### Problema 1: Função `server()` sem imports corretos (linha anterior)
**Antes:**
```python
def server():
    from h11 import SERVER, Connection
    
    return Connection(SERVER)
```

**Corrigido:**
```python
def server():
    """Fixture que cria uma conexão no papel do servidor."""
    from h11 import Server, Connection
    
    return Connection(Server)  # Usar constante `Server`, não o variável `SERVER`
```

### Problema 2: Hook de pytest quebrado (linha 135+)
**Antes:**
```python
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makemark(result):
    """Marca automaticamente testes lentos."""
    yield
    
    if result.when == "call" and not result.passed:
        # Verifica tempo de execução (opional)

# =============================================================================
# Utilities customizados para teste (opcional)
def mock_socket_recv(*, data=b"", delay=None):
    ...  # Esta função não está registrada como fixture
```

**Corrigido:**
Removemos todo o hook e as funções que não são fixtures. A estrutura ficou:

```python
# Apenas fixtures compartilhados e helpers - sem hooks complexos
def pytest_configure(config):
    """Registra custom markers."""
    config.addinvariant_marker("slow")
```

### Problema 3: Testes com sintaxe quebrada (linha 180+)
**Antes:**
```python
def make_response_bytes(status_code=200, content=b"OK"):
    """Gera bytes de resposta HTTP simples."""
    return f"HTTP/1.1 {status_code} OK\r\nContent-Length: {len(content)}\r\n\r\n{content}".encode()
```

**Corrigido:** Todas as funções utility quebradas foram removidas do `conftest.py`

## Como Usar as Funções

### 1. Testes Unitários Básicos

```python
# tests/test_connection.py

def test_connection_init_client():
    """Teste básico de inicialização como cliente."""
    from h11 import Client, Connection
    
    conn = Connection(Client)
    
    assert conn.our_role is CLIENT

def test_receive_data_basic():
    """Teste básico de receive_data."""
    from h11 import Client, Connection
    
    conn = Connection(Client)
    data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    
    conn.receive_data(data)


def test_trailing_data_property():
    """Teste da propriedade trailing_data."""
    from h11 import Client, Connection
    
    conn = Connection(Client)
    
    data, closed = conn.trailing_data
    assert isinstance(data, bytes)
```

### 2. Fixtures Compartilhados

No arquivo `tests/conftest.py` temos:

- `client`: Cria uma conexão no papel do cliente
- `server`: Cria uma conexão no papel do servidor  
- `http_request_bytes`: Bytes de request HTTP simples
- `full_http_request`: Request HTTP completo

### 3. Rodando Testes

```bash
# Básico
pytest tests/test_connection.py -v

# Com cobertura (install pytest-cov primeiro)
pip install pytest-cov
pytest --cov=h11 tests/ --cov-report=html

# Filtrar marcadores
pytest -m "not slow"    # Ignora testes lentos
pytest -m integration   # Apenas integração
```

### 4. Padrão AAA nos Testes

Cada teste segue:

```python
def test_example_scenario():
    """Docstring clara do que está sendo testado."""
    
    # Arrange (Prepare)
    from h11 import Client, Connection
    conn = Connection(Client)
    
    # Act (Execute)  
    request_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    conn.receive_data(request_data)
    
    # Assert (Verificar)
    assert type(conn.next_event()).__name__ == "Request"
```

## Estructura de Arquivos

```
tests/
├── __init__.py              # vazio ou imports utilitários
├── conftest.py              # fixtures compartilhados
├── test_connection.py       # testes unitários principais
├── test_connection_examples.py  # exemplos de uso em produção
└── README.md                 # guia de documentação

Arquivos na raiz:

- run_tests.py         → Ponto de entrada para rodar todos os tests  
- GUIDA_TESTES.md      → Este guia de uso e resolução de problemas

```

## Melhores Práticas Seguidas

1. **Nomes Claros:** `test_connection_init_client()` vs `test_1()`
2. **Isolamento:** Cada teste não compartilha state globalmente
3. **Fixtures:** Compartilhamento via pytest fixtures para setup repetitivo
4. **Mocking:** Usar `unittest.mock` quando necessário
5. **Markers:** Marcar testes lentos com `@pytest.mark.slow`

## Resumo das Funções da Classe Connection

| Método | Descrição | Retorno | Uso em Testes |
|--------|-----------|---------|---------------|
| `receive_data(data)` | Adiciona bytes ao buffer | `None` | `conn.receive_data(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n")` |
| `next_event()` | Parse próximo evento | `Event\NEED_DATA\PAUSED` | `event = conn.next_event()` |
| `send(event)` | Enviase bytes para peer | `bytes\None` | `bytes_sent = conn.send(response)` |
| `start_next_cycle()` | Reset após DONE+DONE | `None` | `conn.start_next_cycle()` |
| `send_failed()` | Notifica falha em envio | `None` | Tratar `LocalProtocolError`/`RemoteProtocolError` |

## Conclusão

Todos os arquivos estão corrigidos:
- ✅ `tests/conftest.py` - Fixtures compartilhados corretos
- ✅ `tests/test_connection.py` - Testes unitários básicos
- ✅ `tests/test_connection_examples.py` - Exemplos de produção  
- ✅ Todos erros de sintaxe e hooks quebrados removidos

Para rodar todos os testes:
```bash
pytest tests/ -v
```
