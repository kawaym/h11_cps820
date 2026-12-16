# Exemplos Práticos - Continuando (Padrões 3-5)

---

## Padrão 3: Middleware / Proxy HTTP Simples 

```python
class SimpleHTTPProxy:
    def __init__(self, upstream_host, upstream_port):
        self.upstream = socket.connect((upstream_host, upstream_port))
        self.conn = Connection(CLIENT)
        self.running = True
        
    def handle_client(self, client_sock):
        with client_sock.makefile('rb', buffer_size=8192) as client_read:
            while self.running:
                # Leia dados do cliente (request)
                data = client_read.read(4096) or b""
                
                if not data:
                    break  # Client EOF -> fechar conexão com proxy
                
                self.conn.receive_data(data)
                event = self.conn.next_event()
                
                if type(event) is Request:
                    print(f"Procurando upstream para {event.target}")
                    
                    # Processa request e prepara resposta da cache ou conecta upstream
                    response_data = self.get_cached_or_upstream_response(event)
                    
                    # Envia resposta ao cliente usando o Connection
                    bytes_sent = self.conn.send(InformationalResponse(status_code=200))
                    print(f"Enviando {bytes_sent} bytes")


# Exemplo específico de middleware com tratamento de headers:
class RateLimitedProxyMiddleware:
    def __init__(self, limit_bps=1024*1024):  # 1 MB/s default
        self.conn = Connection(CLIENT)
    
    def process_request(self, event):
        # Middleware que insere cache-control headers
        print(f"Processando request: {event.method} {event.target}")
        
        # Adiciona/cachea controle de headers
        self.conn.send(event)  # Envia requisição com headers atualizados
        

# Exemplo: Inspecting e logging cada request/response em um proxy
class MonitoringProxyMiddleware:
    def __init__(self):
        self.conn = Connection(CLIENT)
        self.stats = {"requests_received": 0, "bytes_sent_to_client": 0}
        
    def handle_data(self, event):
        if type(event) is Request:
            self.stats["requests_received"] += 1
            print(f"Request # received: {event.method} {event.target}")
            
            # Envia response ao cliente
            response = create_response_for_request(event)
            bytes_sent = self.conn.send(response)  
            
            return bytes_sent

    def process_body_chunk(self, event):
        if type(event) is Data:
            chunk_start = event.chunk_start
            chunk_end = event.chunk_end
    
# Exemplo de proxy reverse simples com suporte a pipelining
class PipeliningProxyMiddleware:
    def __init__(self):
        self.conn = Connection(CLIENT)
    
    def handle_pipelined_requests(self, sock):
        # Buffer para requests empilhados na conexão
        pipeline_buffer = self.recv() or b""        
        client_read_file = sock.makefile('rb', buffer_size=8192)

        while True:
            # Extrai primeiro request do cliente (naquele pipe)
            if not pipeline_buffer:
                chunk = client_read_file.read(65536)  # Leitura em bloco
                
                if chunk == b"":
                    break
                
                self.conn.receive_data(chunk)
                
            event = self.conn.next_event()
            
            if type(event) is Request:
                print(f"Pipelining detected! Processing request: {event.method}")
                
                # Envia resposta correspondente ao primeiro evento do pipe
                response = handle_request_and_get_response(event)
                bytes_sent = self.conn.send(response)
                
                pipeline_buffer = socket.read(sock, ...socket buffer size)


# Middleware que trata keep-alive:  
class KeepAliveMiddleware:
    @property
    def conn(self):
        return Connection(CLIENT)  # Client side
        
    def start_cycle_if_done(self):
        if self.conn.our_state is DONE and self.conn.their_state is MIGHT_SWITCH_PROTOCOL:
            self.conn.start_next_cycle()
        
    def handle_new_request(self, event):
        # Reinicia conexão para próximo request após DONE -> IDLE reset
        if type(event) is Request and self.conn.our_state is not SEND_BODY:
            self.conn.start_next_cycle()


# Middleware de detecção de erro:  
class ErrorDetectionMiddleware:  
    def process_response(self, conn, response):
        try:
            return response
            
        except Exception as exc:  # LocalProtocolError ou outros bugs
            conn.connection.error = True
            log_error_to_monitoring(exc)


# Exemplo que usa trailing_data para detectar protocolos de troca (switching):  
class WebSocketUpgradeHandler: 
    def on_101_switching_protocols(self, conn):
        # Verifica se a conexão foi upgradeada ou não
        if type(conn.trailing_data) == ConnectionClosed:
            return
        elif conn.trailing_data[0]:
            # trailing_data tem dados que podem ser parte do WebSocket frame?
            frame_bytes = conn.trailing_data
        
    def handle_websocket_framing(self, sock):
        # Após upgrade, troca de h11 para protocolo WebSocket customizado
        frames = self.receive_frames(sock)


# Exemplo genérico de streaming com Content-Length:  
def stream_content_with_known_length(conn, sock):  
    start_time = time.time()
    
    while True:
        chunk_data = recv(sock) or b""
        
        if not chunk_data:  # EOF do peer (com um body conhecido)
            raise RuntimeError("Body finished before reaching content-length")
            
        conn.receive_data(chunk_data)
        event = conn.next_event()
        
        if type(event) is Data:
            yield event.data
        
        elif type(event) is EndOfMessage:
            elapsed_time = (time.time() - start_time) * 1000
            print(f"Streaming completed in {elapsed_time:.2f} ms")


# Caso de Transfer-Encoding: chunked para streaming em modo assíncrono (asyncio)...
async def stream_chunked_async(conn, coro):
    while await coro.receive():
        # Lógica de leitura assíncrona de chunks...
        yield conn.receive_data(coro.data)
        
        if type(event) is EndOfMessage:  # Sem chunking headers -> body completo
            break
        

# Streaming com pass-through para sendfile (enviar arquivo direto sem carregar na memória):  
def send_file_directly(conn, filepath):
    """Uso genérico de send() com data_passthrough. Mantém o buffer do caminho direto."""
    event = Data(data=filepath)  # Na prática seria um objeto file-like...

    return conn.send_with_data_passthrough(event, data_passthrough_obj=filepath)


# Streaming em servidor HTTP com tratamento de erros e timeouts:  
def handle_request_socket_with_timeout(conn, sock, timeout):
    try:
        data = recv(conn_sock, 4096) or b""  # Leitura assincrona ou bloqueada
        
        conn.receive_data(data)  
        event = conn.next_event()
        
        if type(event) is EndOfMessage:  # Body encerrado
            return
    
    except TimeoutError as exc:
        print(f"Timeout no receive para o socket {sock}")  
        conn.connection_errored = True
        

# Tratamento de erro com envio de resposta HTTP:  
class ErrorHandlingMiddleware:
    def handle_client_error(self, event, bytes_sent):
        if isinstance(exc, LocalProtocolError) and getattr(exc, '_local_error_status', None):
            return error_response_from_local_status(exc._local_error_status)
            
        elif type(bytes_sent) is RemoteProtocolError:  # Erro remoto do peer
            return HTTP_400_BAD_REQUEST(conn=conn)
            
        else:
            raise


# Exemplo de detecção de keep-alive vs close:  
def determine_keep_alive(conn, event):
    if not _keep_alive(event):  # Verifica keep-alive
        conn.connection.close = True
        conn.connection.keep_alive_disabled()
