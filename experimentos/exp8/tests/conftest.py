"""Configuration for pytest testing with h11 Connection class."""

import pytest


@pytest.fixture
def client():
    """Fixture: cria conexao no papel do cliente para testes."""
    from h11 import Client, Connection
    
    return Connection(Client)


@pytest.fixture  
def server():
    """Fixture: cria conexao no papel do servidor para testes."""
    from h11 import Server, Connection
    
    return Connection(Server)


# =============================================================================
# Fixtures compartilhados para dados HTTP e headers
# =============================================================================

@pytest.fixture
def http_request_bytes():
    """Fixture: bytes de request HTTP simples para testar parsing."""
    return b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"


@pytest.fixture  
def full_http_request():
    """Fixture: Request HTTP completo para simulacao real de socket."""
    return b"GET /api/users HTTP/1.1\r\nHost: api.example.com\r\nAccept: application/json\r\nConnection: keep-alive\r\n\r\n"


@pytest.fixture
def incomplete_request_chunk():
    """Fixture: chunk de request incompleto para testar NEED_DATA scenario."""
    return b"GET / HTTP/1\r\nH"  # Incompleto


@pytest.fixture
def complete_request_chunk():
    """Fixture: chunk de request completo."""
    return b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"


# =============================================================================
# Exemplos de como rodar testes individualmente
# =============================================================================
print("# Para rodar todos os testes:")  
print("# pytest tests/ -v")
print("\n# Com cobertura:")
print("# pip install pytest-cov")
print("# pytest --cov=h11 tests/ --cov-report=html")
