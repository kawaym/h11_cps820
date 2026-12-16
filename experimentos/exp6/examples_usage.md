# Exemplos Práticos de Uso da Classe Connection em h11

## Padrão 1: Servidor HTTP Básico com Keep-Alive

```python
from socket import socket, SOCK_STREAM, SOL_SOCKET, MSG_NAGLE, AF_INET
from h11 import (
    Client, SERVER, ConnectionClosed, Data, EndOfMessage, Request,
    InformationalResponse, Response, send_failing, send_gently
)

def handle_connection(sock: socket):
    conn = Connection(SERVER)
    
    with sock.makefile("rb", buffer_size=8192) as f:
        while True:
            data = f.read(4096) or b""  # EOF returns b""
            
            if data == b"":
                # Conexão fechada pelo cliente (EOF)
                conn.receive_data(b"")
                event = conn.next_event()
                if type(event) is ConnectionClosed:
                    break
                
                continue
            
            # Adiciona dados ao buffer de recepção
            conn.receive_data(data)
            
            # Extrai próximo evento do buffer
            event = conn.next_event()
            
            # 1. Recebemos o Request do cliente
            if type(event) is Request:
                print(f"Recebido request: {event.method} {event.target}")
                
                # Processa o request e prepara resposta (na prática...)
                response = Response(status_code=200, headers=[(b"Content-Type", b"text/plain")], 
                                   reason=b"OK")
                
                # 2. Envia resposta informativa se precisarmos de 100-continue
                if event.headers["expect"] == (b"100-continue",):
                    conn._process_info_response_event(
                        InformationalResponse(status_code=100, headers=[], reason=b"")
                    )
                    f.write(b"HTTP/1.1 100 Continue\r\n\r\n")
            
                # Envia resposta HTTP
                conn.send(response)
                f.write(conn.send(response))
                
            # 3. Recebemos partes do body (Data events)
            elif type(event) is Data:
                print(f"Recebido chunk de dados (len={len(event.data)})")
            
            # 4. Body finalizado
            elif type(event) is EndOfMessage:
                print("Body encerrado, finalizando ciclo")
                
            # 5. Ciclo completo - pode reiniciar ou fechar
            elif event is CLIENT.IDLE or type(event) is ConnectionClosed:
                # Preparar para novo request (keep-alive) se possível
                conn.start_next_cycle()
                
    sock.close()


# Uso básico com socket:
with socket(AF_INET, SOCK_STREAM) as sock1, \
     socket(AF_INET, SOCK_STREAM) as sock2:

    sock2.bind(("localhost", 0))
    sock2.listen(5)
    
    # Escuta conexão e inicia o handler
    conn_server, _ = sock2.accept()
    handle_connection(conn_server)
```

---

## Padrão 2: Cliente HTTP Simples

```python
from h11 import Request, Response, CLIENT

def make_get_request(url):
    # Aqui criamos uma conexão simulada (na prática seria `socket.connect`)
    conn = Connection(CLIENT)
    
    # Criar request para a URL alvo
    req = Request(
        method=b"GET",
        headers=[(b"Host", host)],
        target=parts.path,  # parte da URL após o domínio
        http_version=b"1.1"
    )
    
    # Simular envio pelo socket (na prática seria conn.send(req) e sock.send(...))
    bytes_sent = conn.send(req)
    
    return conn

# Uso genérico para receber respostas:
def receive_from_socket(conn, timeout=60):  # timeout simplificado
    import time

    while True:
        data = recv() or b""  # recv() é sua função de ler do socket
        
        if data == b"":
            conn.receive_data(data)
            event = conn.next_event()
            
            # EOF após DONE significa connection fechada
            if type(event) is ConnectionClosed and conn.our_state is DONE:
                return None  # Conexão fechada
            
        else:
            conn.receive_data(data)
            event = conn.next_event()
            
            # Resposta HTTP do servidor
            if type(event) is Response:
                # Extrai body se houver Content-Length
                headers, start, end = conn.connection.body_reader.get(
                    status_code=event.status_code, method=b"GET")
                
                return Response(
                    status_code=event.status_code,
                    headers=headers,
                    http_version=conn.their_http_version,
                    reason=event.reason
                )

            elif type(event) is EndOfMessage:
                event = conn.next_event()  # Retorna ConnectionClosed geralmente
            
            elif type(event) is Data:
                # Parte do body (para streaming ou chunked transfer encoding...)
                body.append(event.data)
            
            print(f"Conexão terminou")  # Se o servidor fechou a conexão

# Exemplo de parse completo:
def handle_complete_request(conn, sock):
    conn.receive_data(recv() or b"")  # Ler cabeçalhos do request
    
    while not (body_reader and type(body_reader) is None):
        conn.next_event()  # Extrai Request do cliente e Response do servidor
        
        if body_reader:
            body = read_body(sock, len(body_reader))

# Streaming de corpo com Content-Length conhecido:
conn.receive_data(recv())
event = conn.next_event()  # Retorna Request ou Data até o final do body


# Caso mais comum para streaming completo:
def stream_body(conn, sock):
    start_time = time.time()
    
    while True:
        conn.receive_data(recv())
        event = conn.next_event()
        
        if type(event) is EndOfMessage:  # Finalização de body por Content-Length
            return
        
        elif type(event) is Data:
            yield event.data  # Emite dados para caller que processa


# Streaming com Transfer-Encoding: chunked:
def stream_chunked_body(conn, sock):
    while True:
        conn.receive_data(recv())
        
        if conn._reader.state is CHUNKED:
            event = conn.next_event()
            if type(event) is Data:
                yield event.data
        
        elif conn._reader.state is BODY_START:
            # Chega a um evento de EndOfMessage, mas talvez não tenha chunks


# Para clientes WebSocket (upgrade):
def upgrade_to_websocket(conn, sock):
    from h11 import _SWITCH_UPGRADE
    
    # Cliente envia request para upgrade
    conn.send(
        Request(method=b"GET", 
                headers=[(b"Upgrade", b"websocket"), (b"Connection", b"Upgrade")])
    )
    
    # Recebe resposta 101 Switching Protocols
    conn.receive_data(recv())
    event = conn.next_event()
    
    if type(event) is Response and event.status_code == 101:
        # Upgrade bem sucedido, agora pode trocar protocolos (WebSocket...)
        return
    
    elif type(event) is Data or type(event) is EndOfMessage:
        # Se o servidor rejeita...


# Exemplo de cliente com keep-alive explícito:
conn = Connection(CLIENT)  # Client-side

while not closed_or_error(conn.our_state):
    # Recebemos dados do socket...
    conn.receive_data(recv())
    
    # Processa response, body...
    event = conn.next_event()
    
    # Prepara para novo request no mesmo connection (keep-alive)
    if conn.our_state is DONE:
        conn.start_next_cycle()  # Reset para IDLE


# Controle de erro - tratamento de LocalProtocolError / RemoteProtocolError:
try:
    conn.send(some_event)  # Pode levantar LocalProtocolError
    
except LocalProtocolError:
    conn.connection_errored = True
    log_and_shutdown(conn)  # Fechar conexão com erro


# Se a resposta vem fora de ordem (violação protocolo do servidor):
conn.receive_data(recv_some_malformed_response())
event = conn.next_event()  # Pode levantar RemoteProtocolError


# Tratamento de dados que não vêm no momento certo:
if conn.our_state is PAUSED or conn.their_state is DONE:
    # Peer já terminou ciclo - precisa chamar start_next_cycle antes
    if not event_buffer.empty():
        raise RuntimeError("Buffer has data, but peer needs start_next_cycle")


# Caso raro de dados após EOF:
conn.receive_data(b"")  # Fechamento do socket (EOF)
event = conn.next_event()

if type(event) is ConnectionClosed:
    pass  
elif type(event) is Data or type(event) is EndOfMessage:
    raise RuntimeError("Data arrived after EOF? Unexpected!")


# Caso raro de EOF mas ainda tentando ler body grande:
conn.receive_data(b"")  # Conexão fechada inesperadamente
event = conn.next_event()

if event is NEED_DATA and not conn._receive_buffer_closed:
    # Ainda esperando dados, mas conexão fechou - erro do peer?
    raise RemoteProtocolError("peer closed connection before completing body")
elif event is NEED_DATA and conn._receive_buffer_closed:
    # Conexão realmente fechada (EOF), pode lançar 599 ou similar


# Tamanho máximo de evento incompleto:
conn = Connection(max_incomplete_event_size=16*1024)  # 16 KB default

try:
    conn.receive_data(large_unparseable_request())  # > 16 KB
    event = conn.next_event()
except RemoteProtocolError as e:
    if e.args == ["Receive buffer too long", ...]:
        return HTTP_431_response(conn=conn)


# Envio em modo "sendfile" (pass-through):
def send_with_file_pass_through(conn, event):
    """Mantém o objeto da origem direto para evitar join de bytearray."""
    data_list = conn.send_with_data_passthrough(event)
    
    if data_list:  # List of bytes-like objects, pode ter pass-through direto
        sock.sendall(data_list[0])  # Passa o objeto original do arquivo


# Tratamento de headers malformados ou invalidos:
try:
    conn.receive_data(malformed_request())
except LocalProtocolError:
    return HTTP_400_bad_request(conn)


# Uso comum em servidor web proxy simples:
def proxy_client_connect_to_server(server_addr, server_port):
    try:
        sock = socket.connect((host_or_ip(), port))
        
        conn = Connection(CLIENT)
        
        while True:
            data = recv(sock) or b""
            
            if data == b"":
                # Conexão com servidor fechada - erro de upstream?
                raise RemoteProtocolError("Upstream closed connection")
            
            conn.receive_data(data)
            event = conn.next_event()
            
            if type(event) is ConnectionClosed:
                return  # Conexão normal finalizada
            
            elif type(event) is Request:
                # Request completo do servidor para upstream (proxy reverse...)
                pass


# Caso de resposta informativa + upgrade (101 Switching Protocols):
def handle_upgrade_response(conn, sock):
    while True:
        data = recv(sock) or b""
        
        conn.receive_data(data)
        event = conn.next_event()
        
        # Verifica se é a etapa inicial da troca de protocolo...
        if type(event) is InformationalResponse and event.status_code == 100:
            pass
        
        elif type(event) is InformationalResponse and event.status_code == 101:
            return event  # Switching Protocols bem sucedido
            
        else:
            pass
