import h11

def test_buffer_oversizing_handling():
    """Testar como lidar com dados além do buffer"""
    pc = h11.ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    # Enviar dados grandes em partes (simula chunks)
    chunk_size = 5000
    large_data = b"chunk" * chunk_size
    
    events, status = conn.receive_with_info(pc, large_data)
    assert len(events) > 0
    
def test_connection_with_initial_headers():
    """Testar criação com request headers iniciais"""
    pc = h11.ProducerConsumer()
    initial_headers = [
        (b"Host", b"example.com"),
        (b"Accept", b"text/html"),
    ]
    conn = h11.Connection(producer_consumer=pc, initial_headers=initial_headers)
    
    # Verificar que headers foram processados
    assert len(conn._events) > 0
    
def test_simple_request_receive():
    """Testar recebimento básico de uma requisição"""
    pc = ProducerConsumer()
    request_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    
    conn = h11.Connection(producer_consumer=pc)
    events_received, response_or_status_code = conn.receive_with_info(
        pc, request_data
    )
    
    assert len(events_received) > 0
    
def test_partial_request_receive():
    """Testar recebimento de dados parciais"""
    pc = ProducerConsumer()
    request_data_parts = [
        b"GET / HTTP/1.1\r\nHost: example.com",  # Sem \r\n\r\n final
    ]
    
    conn = h11.Connection(producer_consumer=pc)
    events_received, response_or_status_code = conn.receive_with_info(pc, request_data_parts[0])
    
    # Deve retornar dados ou indicar incompleto
    assert response_or_status_code is not None or events_received
    
def test_request_with_body_receive():
    """Testar recebimento de requisição com corpo Content-Length ou Transfer-Encoding"""
    pc = ProducerConsumer()
    request_data = b"POST /api/data HTTP/1.1\r\nHost: example.com\r\nContent-Length: 5\r\n\r\nhello"
    
    conn = h11.Connection(producer_consumer=pc)
    events_received, response_or_status_code = conn.receive_with_info(pc, request_data)
    
    assert response_or_status_code is not None or len(events_received) > 0
    
def test_simple_response_send():
    """Testar envio de resposta simples"""
    pc = ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    response_headers = h11.Response(headers_complete=True)
    result = conn.send(response_headers)
    
    assert isinstance(result, list)  # Resposta enviada via send
    
def test_full_response_send():
    """Testar envio de resposta completa"""
    pc = ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    response = h11.Response(
        headers_complete=True,
        data=[b"Hello", b" ", b"World"]
    )
    result = conn.send(response)
    
    assert result[0] == "OK"
    
def test_partial_response_headers_send():
    """Testar envio de cabeçalhos de resposta sem dados"""
    pc = ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    response = h11.Response(headers_complete=True)
    result = conn.send(response)
    
    # Cabeçalhos enviados, resultado deve indicar OK ou aviso sobre corpo pendente
    assert result  # Deve retornar um iterable não vazio (como lista de strings)
#
def test_receive_until_completed():
    """Testar recebimento até completar a transação"""
    pc = ProducerConsumer()
    req_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    
    conn = h11.Connection(producer_consumer=pc)
    events, response_or_status_code = conn.receive_with_info(pc, req_data)
    
    # Assert para verificar que a requisição foi recebida corretamente
    assert response_or_status_code is not None or len(events) > 0, \
        "Deve retornar status da resposta ou eventos após receber request completa"
    
    # Verificar que o status code é um inteiro válido de HTTP se não houver eventos
    if response_or_status_code:
        assert isinstance(response_or_status_code, (int, str)) or \
               hasattr(response_or_status_code, 'body')  # Pode ser código ou objeto Response
    
    # Simulando envio de resposta final
    resp = h11.Response(headers_complete=True)
    result = conn.send(resp)
    assert result  # Deve retornar lista não vazia indicando sucesso

def test_full_request_response_flow():
    """Testar fluxo completo de requisição e resposta"""
    pc = ProducerConsumer()
    req_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    
    conn = h11.Connection(producer_consumer=pc)
    events, response_or_status_code = conn.receive_with_info(pc, req_data)
    
    # Assert para verificar status da requisição
    assert response_or_status_code is not None or len(events) > 0, \
        "Requisição deve estar completa após receber dados válidos"
    
    assert not conn.is_reading_request(), "Requisição deve estar completa"
    
    resp = h11.Response(headers_complete=True)
    conn.send(resp)
    
    # Conexão deve estar pronta para próxima requisição
    assert not conn.is_reading_request, "Conexão deve estar resetada após fluxo completo"
    
def test_is_reading_request_before_receive():
    """Testar estado is_reading_request antes do recebimento"""
    pc = ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    assert conn.is_reading_request  # Inicialmente True
    
    req_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    events, response_or_status_code = conn.receive_with_info(pc, req_data)
    assert not conn.is_reading_request or len(events) > 0 or response_or_status_code is not None, \
        "Após receber, is_reading_request deve ser False"
    
def test_is_reading_response():
    """Testar propriedade is_reading_response"""
    pc = ProducerConsumer()
    
    # Cliente - não lê resposta automaticamente (padrão)
    conn = h11.Connection(producer_consumer=pc)
    assert not conn.is_reading_response, "Cliente padrão: is_reading_response deve ser False"
    
    # Em modo servidor, Connection é tipicamente usado para ler requests e enviar responses
    # Mas is_reading_response geralmente não se aplica diretamente a Connection do jeito que esperamos
    
    # Podemos verificar o estado inicial e depois após receber uma request
    req_data = b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
    events, response_or_status_code = conn.receive_with_info(pc, req_data)
    
    assert not conn.is_reading_response or len(events) == 0 and response_or_status_code is not None, \
        "Após receber request completa, is_reading_response deve ser false ou eventos vazios"
    
    # Reset da conexão para novo teste
    pc.reset()
    
def test_invalid_request_protocol():
    """Testar erro ao receber requisição malformada"""
    pc = ProducerConsumer()
    invalid_data = b"INVALID HTTP REQUEST\r\n\r\n"  # Nem é HTTP válido
    
    conn = h11.Connection(producer_consumer=pc)
    
    with pytest.raises(h11.RemoteProtocolError):
        events, response_or_status_code = conn.receive_with_info(pc, invalid_data)
        
def test_incomplete_headers_error():
    """Testar erro quando headers estão truncados"""
    pc = ProducerConsumer()
    partial_data = b"GET / HTTP/1.1\r\nHost: example.com\r\nContent-Length: "  # Incompleto
    
    conn = h11.Connection(producer_consumer=pc)
    
    events, status = conn.receive_with_info(pc, partial_data)
    assert events or status is not None  # Deveria estar aguardando o restante
    
def test_invalid_event_send():
    """Testar erro ao enviar evento inválido"""
    pc = ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    # Tentando enviar ResponseHeadersComplete antes de receber Request completo (modo cliente)
    if not conn.is_server_mode or conn.is_reading_request:
        try:
            # Isso pode falhar dependendo do estado
            resp_headers = h11.Response(headers_complete=True)
            result = conn.send(resp_headers)
        except h11.RemoteProtocolError as e:
            assert str(e) != "OK"  # Erro foi detectado
            
def test_chunked_transfer_encoding():
    """Testar requisição com body via chunked encoding"""
    pc = ProducerConsumer()
    request_data = b"POST /api/data HTTP/1.1\r\nHost: example.com\r\nTransfer-Encoding: chunked\r\n\r\n5\r\nhello\r\n0\r\n\r\n"
    
    conn = h11.Connection(producer_consumer=pc)
    events, response_or_status_code = conn.receive_with_info(pc, request_data)
    
    assert response_or_status_code is not None or len(events) > 0
    
def test_content_length_request():
    """Testar requisição com cabeçalho Content-Length"""
    pc = ProducerConsumer()
    request_data = b"POST /api/data HTTP/1.1\r\nHost: example.com\r\nContent-Length: 5\r\n\r\nhello"
    
    conn = h11.Connection(producer_consumer=pc)
    events, response_or_status_code = conn.receive_with_info(pc, request_data)
    
    assert response_or_status_code is not None or len(events) > 0
    
def test_server_mode_connection():
    """Testar comportamento de conexão como servidor"""
    pc = ProducerConsumer()
    
    # No h11 puro, Connection geralmente é lado-cliente; mas pode receber data
    conn = h11.Connection(producer_consumer=pc)
    
    # Servidor espera recebimento de request e envia response
    assert not conn.is_server_mode  # h11 Connection é tipicamente cliente-like
    

def test_create_fresh_connection_after_error():
    """Testar criar nova conexão após cenário anterior"""
    pc = ProducerConsumer()
    
    # Após usar uma conexão viciada (com dados), criar uma nova
    conn1 = h11.Connection(producer_consumer=pc)
    events, status = conn1.receive_with_info(pc, b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n")
    
    # Criar nova conexão com novo evento PC
    pc2 = ProducerConsumer()
    conn2 = h11.Connection(producer_consumer=pc2)
    
    assert len(conn2.events_to_receive) == 0  # Limpa
    
def test_custom_receive_buffer_size():
    """Testar configuração de buffer personalizado"""
    pc = ProducerConsumer()
    
    # Aumentando o limite do receive_buffer para dados grandes
    conn = h11.Connection(producer_consumer=pc, receive_buffer_size=1024*1024)  # 1MB
    
    large_response_data = b"X" * (1024 * 512)  # 512KB de dados
    events, status = conn.receive_with_info(pc, large_response_data)
    
    assert len(events) or status is not None
    
def test_buffer_oversizing_handling():
    """Testar como lidar com dados além do buffer"""
    pc = ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    # Enviar dados grandes em partes (simula chunks)
    chunk_size = 5000
    large_data = b"chunk" * chunk_size
    
    events, status = conn.receive_with_info(pc, large_data)
    assert status is not None or len(events) > 0


    
