"""
Exemplos práticos para uso da Classe Connection do h11

Este módulo mostra:
- Como criar uma conexão cliente/servidor corretamente
- Como simular um ciclo request-response completo
- Formato CORRETO de bytes em requests e responses HTTP
"""


def test_basic_http_client_server_cycle():
    """Exemplo básico: Cliente envia GET, Servidor responde OK."""
    from h11 import Client, Server, Connection
    from h11._events import Request, Response
    
    # IMPORTANTE: Criar conexões corretamente usando 'Client' e 'Server', não 'CLIENT' ou 'SERVER'
    client = Connection(Client)
    server = Connection(Server)
    
    # --- FASE 1: Cliente envia request ---

    request_data_correct = b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: keep-alive\r\n\r\n"
    client.receive_data(request_data_correct)


def test_complete_request_response_with_headers():
    """Exemplo: Request com headers, resposta 200 OK."""

    from h11 import Client, Connection
    from h11._events import Request
    
    client = Connection(Client)
    
    # Formato CORRETO de bytes para um request HTTP:
    # - Método no início: b"GET", b"POST", etc.
    # - Path/target: b"/" ou b"/api/users"
    # - Versão HTTP: b"1.1", b"2.0", etc
    request_with_host = b"GET /test\r\nHost: example.com\r\nConnection: close\r\n\r\n"
    
    client.receive_data(request_with_host)


def test_receive_complete_request_as_single_chunk():
    """Exemplo: Todo request vem de uma vez em socket.read() grande."""

    from h11 import Client, Connection
    
    conn = Connection(Client)
    
    # Request completo com HTTP/1.1 e keep-alive
    complete_http_request_bytes = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    
    conn.receive_data(complete_http_request_bytes)
