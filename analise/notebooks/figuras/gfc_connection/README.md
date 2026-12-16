# Grafo de fluxo de controle de h11.Connection

[Mapa navegável dos painéis](00_mapa.svg) · [Mapa em PNG](00_mapa.png)

O grafo usa a implementação de [h11/_connection.py](https://github.com/python-hyper/h11/blob/62c5068c971579d61fa1b55373390e12f25fd856/h11/_connection.py#L151) no commit `62c5068c971579d61fa1b55373390e12f25fd856`. O arquivo é byte a byte igual ao `src/_connection.py` dos experimentos. Cada método tem sua própria entrada e suas saídas. No mapa, os painéis são clicáveis e as setas identificam o método chamado, a propriedade lida ou a continuação do fluxo.

| Painel | Fluxos |
| --- | --- |
| [P01 · Inicialização](01_inicializacao.svg) | `__init__` |
| [P02 · Propriedades](02_propriedades.svg) | `states`, `our_state`, `their_state`, `they_are_waiting_for_100_continue` e `trailing_data` |
| [P03 · Buffer e leitor](03_buffer_e_leitor.svg) | `receive_data` e `_extract_next_receive_event` |
| [P04 · Recepção de um evento](04_next_event.svg) | `next_event`, incluindo a captura e a propagação de exceções |
| [P05 · Eventos e troca de protocolo](05_eventos.svg) | Primeira parte de `_process_event` e `_server_switch_event` |
| [P06 · Atualizações após o processamento](06_atualizacoes.svg) | Continuação de `_process_event`, a partir da linha 288 |
| [P07 · Estado e entrada e saída](07_estado_e_io.svg) | `start_next_cycle`, `_process_error`, `_get_io_object` e `_respond_to_state_changes` |
| [P08 · Envio de um evento](08_envio.svg) | `send`, `send_with_data_passthrough` e `send_failed` |
| [P09 · Cabeçalhos de resposta](09_cabecalhos.svg) | `_clean_up_response_headers_for_sending` |

Os losangos representam condições, com arestas **sim** e **não**. Os testes com `and` e `or` aparecem na ordem de avaliação, incluindo o curto-circuito. Os blocos azuis com `↗` mostram chamadas ou leituras de propriedades da classe e indicam o painel de destino. As setas vermelhas tracejadas mostram fluxo excepcional. O grafo representa `raise`, falhas de `assert`, exceções em chamadas nos blocos `try` e a exceção especificada para `start_next_cycle()`. As funções auxiliares e os objetos externos à classe aparecem como operações no ponto da chamada.

Os nove painéis incluem os 19 métodos e propriedades executáveis da classe. As arestas de fluxo normal incluem os passos sequenciais, as bifurcações e os retornos. A cobertura de ramos relatada pelo Coverage.py usa os destinos dos pontos de bifurcação e tem seu próprio denominador.

O [script de geração](../../../scripts/gerar_gfc_connection.py) lê a AST do código Python e renderiza os painéis com Graphviz. Para gerar novamente, execute a partir da raiz do workspace:

```sh
python3 analise/scripts/gerar_gfc_connection.py
```
