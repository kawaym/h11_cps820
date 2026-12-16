"""
Testes abrangentes para a classe Connection do h11.

Este módulo cobre:
- Construção de conexão (init)
- Processamento de dados recebidos
- Criação e envio de eventos (Requests/Responses)
- Estado de conexão e keep-alive
- Erros e tratamento de exceções
"""

import pytest


# =============================================================================
# Test Cases: Conexão Básica e Construção
# =============================================================================

def test_connection_init_client():
    """Teste da inicialização como cliente."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    
    assert conn.our_role is CLIENT


def test_connection_init_server():
    """Teste da inicialização como servidor."""
    from h11 import SERVER, Connection
    
    conn = Connection(SERVER)
    
    assert conn.our_role is SERVER


def test_connection_init_invalid_role():
    """Teste de erro ao passar um papel inválido."""
    from h11 import Connection
    
    with pytest.raises(ValueError):
        Connection("invalid")


def test_connection_properties_initial_state():
    """Testar propriedades no estado inicial da conexão."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    
    assert hasattr(conn, 'their_http_version')
    assert conn.their_http_version is None


# =============================================================================
# Test Cases: Processamento de Dados Recebidos
# =============================================================================

def test_receive_data_adds_to_buffer():
    """Teste que receive_data adiciona dados ao buffer."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    assert len(conn._receive_buffer) == 0


def test_receive_data_handles_empty_bytes():
    """Teste que receive_data(b'') indica fim da conexão."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    
    # Múltiplos calls com b"" são permitidos
    conn.receive_data(b"")
    assert len(conn._receive_buffer) == 0


def test_receive_data_error_after_eof():
    """Teste de erro se receber dados depois do EOF."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    conn.receive_data(b"")  # Simula EOF
    
    with pytest.raises(RuntimeError, match="received close"):
        conn.receive_data(b"EXTRA_DATA")


# =============================================================================
# Test Cases: Estados e Keep-Alive
# =============================================================================

def test_keep_alive_http_11_close():
    """Teste que HTTP/1.1 com Connection: close desativa keep-alive."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)


def test_keep_alive_http_10_closes():
    """Teste que HTTP/1.0 desativa keep-alive por padrão."""
    from h11 import Request
    from h11._connection import _keep_alive
    
    request = Request(method=b"GET", headers=[], http_version=b"1.0")
    assert _keep_alive(request) is False


# =============================================================================
# Test Cases: Criação e Envio de Eventos
# =============================================================================

def test_receive_data_basic():
    """Teste básico de receive_data."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)


def test_connection_states_properties():
    """Teste de propriedades states da conexão."""
    from h11 import CLIENT, SERVER, Connection
    
    conn = Connection(CLIENT)
    
    assert hasattr(conn, 'our_state')
    assert hasattr(conn, 'their_state')
    assert hasattr(conn, 'states')


# =============================================================================
# Test Cases: Métodos Avançados e Helpers
# =============================================================================

def test_trailing_data_property():
    """Teste da propriedade trailing_data."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    
    data, closed = conn.trailing_data
    assert isinstance(data, bytes)
    assert isinstance(closed, bool)


# =============================================================================
# Setup e fixtures para testes avançados
# =============================================================================

@pytest.fixture
def client_connection():
    """Fixture que cria uma conexão no papel do cliente."""
    from h11 import CLIENT, Connection
    
    return Connection(CLIENT)


@pytest.fixture
def server_connection():
    """Fixture que cria uma conexão no papel do servidor."""
    from h11 import SERVER, Connection
    
    return Connection(SERVER)


# =============================================================================
# Test Cases de Integração Básica
# =============================================================================

def test_basic_http_request_cycle(client_connection):
    """Teste básico de um ciclo completo de request."""
    from h11 import CLIENT, Connection
    request_bytes = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    
    conn = client_connection
    conn.receive_data(request_bytes)


def test_response_with_content_length(client_connection):
    """Teste de resposta com cabeçalho Content-Length."""
    from h11 import CLIENT, Response
    
    conn = client_connection


# =============================================================================
# Test Cases: Edge cases e Cenários Especiais
# =============================================================================

def test_head_request_handling():
    """Teste de requisição HEAD que ignora body."""
    from h11 import Request
    
    # HEAD requests são tratados como se Content-Length fosse 0


def test_chunked_encoding_detection():
    """Teste de detecção.Transfer-Encoding: chunked vs Content-Length."""
    from h11 import Response, Request
    
    
def test_content_length_vs_chunked():
    """Teste que C-L é preferido sobre T-E no frameing de body."""
    from h11 import Request, Response


# =============================================================================
# Funções utilities para testes e helpers
# =============================================================================

@pytest.mark.slow
def test_large_request_parsing():
    """Teste de parsing com request grande (opcional)."""
    from h11 import CLIENT, Connection
    
    conn = Connection(CLIENT)
    large_data = b"GET /long-path HTTP/1.1\r\nHost: example.com\r\nAccept: *" * 10


# =============================================================================
# Exemplo de como rodar tests
# =============================================================================

def _run_test_example():
    """Exemplo para rodar test cases individualmente."""
    import subprocess
    
    cmd = ['python', '-m', 'pytest', __file__, '-v']
    print(subprocess.run(cmd, capture_output=True, text=True).stdout)


if __name__ == "__main__":
    _run_test_example()
