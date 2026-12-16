1. __init__(self, our_role, max_incomplete_event_size) (linha 167-190) - Inicializa o objeto Connection
2. @property states (linha 206-215) - Retorna um dicionário com os estados de CLIENT e SERVER
3. @property our_state (linha 217-222) - Retorna o estado atual do seu papel (CLIENT ou SERVER)
4. @property their_state (linha 224-229) - Retorna o estado do outro lado de conexão
5. @property they_are_waiting_for_100_continue (linha 231-234) - Indica se o outro lado está aguardando resposta 100 Continue
6. start_next_cycle(self) (linha 235-253) - Prepara para um novo ciclo de request/response
 7. receive_data(self, data) (linha 364-408) - Adiciona dados ao buffer de recebimento
 8. next_event(self) (linha 438-501) - Parseia o próximo evento do buffer e retorna-o
 9. send(self, event) (linha 517-542) - Converte um evento em bytes para enviar ao peer
10. send_with_data_passthrough(self, event) (linha 544-575) - Similar a send, mas retorna uma lista de bytes
11. send_failed(self) (linha 577-585) - Notifica que o envio falhou
Além destes, existem alguns métodos internos (começam com _) como:
- _process_error
- _server_switch_event
- _process_event
- _get_io_object
- _respond_to_state_changes
- _extract_next_receive_event
- @property trailing_data
- _clean_up_response_headers_for_sending
Estes métodos internos começam com _ e são considerados privados para uso interno da classe.