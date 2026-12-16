"""
Testes unitários básicos para a biblioteca h11.

Fluxo correto:
- SERVER com receive_data/next_event parseia REQUESTs recebidas do peer  
- SERVER usa send() para enviar RESPOSTAS ao peer
"""
import h11


def test_parse_simple_get_request():
    """Teste 1: Parse uma requisição GET simples."""

    conn = h11.Connection(our_role=h11.SERVER)
    
    request_data = b"GET / HTTP/1.1\r\nHost: example.com\r\nConnection: close\r\n\r\n"
    conn.receive_data(request_data)
    event = conn.next_event()

    assert isinstance(event, h11.Request)
    assert event.method == b"GET"
    assert event.target == b"/"
    assert event.http_version == b"1.1"

    headers = dict(event.headers)
    assert headers[b"host"] == b'example.com'


def test_parse_post_with_body():
    """Teste 2: POST request com content-length."""

    conn = h11.Connection(our_role=h11.SERVER)
    
    request_data = b"POST /api/data HTTP/1.1\r\nHost: api.example.com\r\nContent-Length: 5\r\nConnection: close\r\n\r\nhello"

    conn.receive_data(request_data)
    event = conn.next_event()

    assert isinstance(event, h11.Request)
    assert event.method == b"POST"


def test_send_informational_response_100():
    """Teste 3: Enviar resposta informativa (1xx)."""

    conn = h11.Connection(our_role=h11.SERVER)
    conn.receive_data(b"GET / HTTP/1.1\r\nHost: example.com\r\nExpect: 100-continue\r\nConnection: close\r\n\r\n")
    event = conn.next_event()
    assert isinstance(event, h11.Request)

    info_response = h11.InformationalResponse(
        status_code=100,
        headers=[],
        reason=b"Continue",
    )

    bytes_sent = conn.send(info_response)
    assert isinstance(bytes_sent, bytes)


def test_informational_response_must_be_in_range_100_to_200():
    """Teste 4: Informação response deve ter status code entre 100 e 200."""
    info_response = h11.InformationalResponse(
        status_code=100,
        headers=[],
        reason=b"OK",
    )
    assert info_response.status_code in range(100, 200)


def test_informational_response_with_invalid_status_raises_error():
    """Teste 5: Status code fora de [100, 200) deve levantar LocalProtocolError."""
    try:
        h11.InformationalResponse(status_code=200, headers=[], reason=b"Invalid")
        assert False
    except h11.LocalProtocolError:
        pass


def test_response_status_code_validation():
    """Teste 6: Response status code deve estar em [200, 1000)."""
    response = h11.Response(status_code=200, headers=[], reason=b"OK")
    assert response.status_code == 200


def test_response_with_invalid_status_code_raises_error():
    """Teste 7: Response com status code fora de [200, 1000) deve levantar LocalProtocolError."""
    try:
        h11.Response(status_code=199, headers=[], reason=b"Invalid")
        assert False
    except h11.LocalProtocolError:
        pass


if __name__ == "__main__":
    tests = [test_parse_simple_get_request, test_parse_post_with_body, 
             test_send_informational_response_100, test_informational_response_must_be_in_range_100_to_200,
             test_informational_response_with_invalid_status_raises_error,
             test_response_status_code_validation, test_response_with_invalid_status_code_raises_error]
    
    for test_func in tests:
        try:
            test_func()
            print(f"  {test_func.__name__}: OK")
        except Exception as e:
            print(f"  {test_func.__name__}: FAIL - {e}")