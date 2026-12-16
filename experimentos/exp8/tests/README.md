# Testes para h11 Connection Class

## Visão Geral

Este diretório contém testes para a classe `Connection` da biblioteca **h11**.

### Estrutura de Testes

```
tests/
├── __init__.py              # Módulo inicial
├── test_connection.py       # Testes completos para Connection
└── data/                    # Arquivos de teste HTTP reais (opcional)
```

## Documentação dos Testes

### Funcionalidades Testadas

1. **Construção Básica**
   - `Connection(CLIENT)` → Cliente
   - `Connection(SERVER)` → Servidor
   - Erro ao passar papel inválido

2. **Buffer de Recebimento**
   - `receive_data(data)` adiciona dados ao buffer
   - `receive_data(b'')` indica EOF
   - Detecta erro se receber após EOF

3. **Processamento de Eventos**
   - `next_event()` retorna evento ou sentinel (NEED_DATA, PAUSED)
   - Integração com o state machine

4. **Keep-Alive e Conexões Persistentes**
   - HTTP/1.1 sem Connection: close → keep-alive
   - Connection: close desativa keep-alive
   - HTTP/1.0 sempre fecha conexão

5. **Envio de Eventos**
   - `send(event)` converte em bytes
   - Preparação de headers (Content-Length, Transfer-Encoding)

6. **Tratamento de Erros**
   - `send_failed()` muda estado para ERROR
   - LocalProtocolError vs RemoteProtocolError

7. **Propriedades**
   - `our_role`, `their_role`
   - `our_state`, `their_state`
   - `their_http_version`
   - `trailing_data` (dados não processados)
   - `states` (dictonário de estados)

### Rodar os Testes

```bash
# Básico: rodar todos os testes
pytest tests/test_connection.py -v

# Com cobertura do código
pip install pytest-cov
pytest --cov=h11 --cov-report=html tests/test_connection.py
open htmlcov/index.html

# Filtrar tipos de teste
pytest -m "not slow"   # Ignorar testes lentos
pytest -x              # Parar no primeiro falha

# Verificar tempo de execução (instale pytest-timeout)
pip install pytest-timeout
pytest --timeout=30 tests/test_connection.py
```

### Pattern AAA nos Testes

Cada teste segue o padrão Arrange-Act-Assert:

```python
def test_receive_data_appends_single_chunk():
    # Arrange (Prepare)
    from h11 import CLIENT, Connection
    conn = Connection(CLIENT)
    
    # Assert inicial
    assert len(conn._receive_buffer) == 0
    
    # Act (Execute)
    test_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    conn.receive_data(test_data)
    
    # Assert (Verify)
    assert len(conn._receive_buffer) == len(test_data)
```

## Melhores Práticas Seguidas

### 1. Nomeação Clara
```python
# Bom
def test_receive_data_appends_single_chunk():
    pass

# Ruim  
def test_1():
    pass
```

### 2. Testes Isolados
Cada teste é independente - um falha não afeta o outro.

### 3. Mocking Quando Necessário
Use `unittest.mock` para simular sockets externos ou responses de rede.

### 4. Fixtures Compartilhados
Use fixtures (pytest 3.0+) para setup reutilizável com `@pytest.fixture`.

### 5. Markers de Execução
- `--slow`: Para testes que levam > X segundos
- `@pytest.mark.integration`: Testes de integração completos

## Como Adicionar Novos Testes

1. **Encontre o método/propriedade no _connection.py**
2. **Crie um teste básico (AAA pattern)**
3. **Cenários edge case e exceções**
4. **Performance tests com @pytest.mark.slow (opcional)**

### Exemplo: Novo Teste para `next_event`

```python
def test_next_event_returns_paused_when_done_no_start_cycle():
    """Testar que next_event retorna PAUSED em DONE sem start_next_cycle."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    
    # Simular que o peer está DONE e não chamamos start_next_cycle
    # Assert final


def test_next_event_needs_data():
    """Testar retorno de NEED_DATA quando falta dados parciais."""
    from h11 import CLIENT, Connection, NEED_DATA
    
    conn = Connection(CLIENT)
    partial_data_incomplete_request = b"GET / HTTP/1.1\r\nHost: example"
    
    # Act
    event = conn._extract_next_receive_event()
    
    # Assert (deve ser NEED_DATA antes de receber todo o request)
```

## Testando o Código Fonte do h11

Se você está desenvolvendo o próprio repositorio do h11:

```bash
# Instalar em development mode
pip install -e .  

# Rodar testes originais + seus
pytest tests/ -v --cov=h11 --cov-report=terminal

# Para rodar os testess do próprio projeto h11 (se houver)
pytest tests/*.py tests/**/*.py -v
```

## Debugging Testes

```bash
# Ver detalhes completos ao falhar um teste
pytest -v -s  # 's' para print debug das mensagens
--tb=long    # Mostrando stack trace completo

# Execução passo-a-passo nos testes que falharam
pytest --continue-on-collection-errors tests/::test_nome
```

## Integração CI/CD

Para usar em GitHub Actions ou GitLab CI:

```yaml
# .github/workflows/test-yaml
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.8", "3.9", "3.10"]
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v4
        with:
          python-version: ${{ matrix.python-version }}
        
      - run: pip install pytest pytest-cov
        
      - run: pytest tests/test_connection.py -v --cov=h11
    
  coverage-check:
    runs-on: ubuntu-latest
    steps:
      # ... instalação ...
      - run: pytest --cov=h11 --cov-fail-under=80
```

## Referências

- [Python Testing Patterns](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [h11 Documentation](https://www.python-http.org/h11/)
- [pytest Best Practices](https://docs.pytest.org/en/stable/logging.html)
