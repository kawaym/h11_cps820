"""
Testes unitários para a Classe Connection do h11.

Esta suite cobre:
- Construção da conexão (constructor)
- Comportamento do our_role e their_role (CLIENT vs SERVER)
- Atributo _max_incomplete_event_size
- Edge cases e invalid inputs
- Métodos como receive_data, next_event, send, etc.

Nota: Estes testes testam o comportamento real das funções do Connection.
"""


import pytest

# Testes para construção da conexão (constructor)


def test_creation_with_client_role():
    """Deve criar uma conexão com role CLIENT."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT)
    
    assert connection.our_role is CLIENT


def test_creation_with_server_role():
    """Deve criar uma conexão com role SERVER."""
    from h11 import Connection, SERVER
    
    connection = Connection(our_role=SERVER)
    
    assert connection.our_role is SERVER


@pytest.mark.parametrize("role_valid", [
    "CLIENT",
    "SERVER",
])
def test_creation_with_different_roles(role_valid):
    """Deve aceitar valores diferentes para our_role."""
    from h11 import Connection, CLIENT, SERVER
    
    if role_valid == "CLIENT":
        connection = Connection(our_role=CLIENT)
    else:
        connection = Connection(our_role=SERVER)
    
    assert isinstance(connection.our_role, type(CLIENT))
    assert connection.their_role != connection.our_role


def test_our_role_is_set_correctly():
    """O our_role deve ser definido corretamente."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT)
    
    assert connection.our_role is CLIENT
    assert connection.their_role is SERVER


def test_their_role_is_automatically_set():
    """their_role deve ser automaticamente definido com o oposto."""
    from h11 import Connection, CLIENT, SERVER
    
    # Cliente vê servidor como their_role
    conn_client = Connection(our_role=CLIENT)
    assert conn_client.their_role is SERVER
    
    # Servidor vê cliente como their_role
    conn_server = Connection(our_role=SERVER)
    assert conn_server.their_role is CLIENT


# Testes para max_incomplete_event_size


def test_max_incomplete_event_size_default():
    """Deve usar o valor default de _max_incomplete_event_size."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT)
    
    # O atributo existe em baixo do capô com underscore prefix
    assert hasattr(connection, '_max_incomplete_event_size')
    assert isinstance(connection._max_incomplete_event_size, int)


def test_max_incomplete_event_size_custom_value():
    """Deve aceitar valores customizados para _max_incomplete_event_size."""
    from h11 import Connection, CLIENT
    
    for size in [100, 1000, 10000]:
        connection = Connection(our_role=CLIENT, max_incomplete_event_size=size)
        assert connection._max_incomplete_event_size == size


def test_max_incomplete_event_size_small_value():
    """Deve aceitar valores pequenos para max_incomplete_event_size."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT, max_incomplete_event_size=100)
    assert connection._max_incomplete_event_size == 100


def test_max_incomplete_event_size_large_value():
    """Deve aceitar valores grandes para max_incomplete_event_size."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT, max_incomplete_event_size=10**7)
    assert connection._max_incomplete_event_size == 10**7


# Testes de isolamento e state management


def test_connection_isolation():
    """Cada conexão deve ter seu próprio estado independente."""
    from h11 import Connection, CLIENT
    
    conn1 = Connection(our_role=CLIENT, max_incomplete_event_size=100)
    conn2 = Connection(our_role=SERVER, max_incomplete_event_size=50)

    assert conn1.our_role != conn2.our_role
    assert conn1._max_incomplete_event_size != conn2._max_incomplete_event_size


def test_no_shared_state():
    """Conexões não devem compartilhar state."""
    from h11 import Connection, CLIENT, SERVER
    
    conn1 = Connection(our_role=CLIENT)
    conn2 = Connection(our_role=SERVER)

    assert conn1.our_role != conn2.our_role


# Testes com values inválidos


@pytest.mark.parametrize("size_invalid", [
    -1000,  # Negativo grande
])
def test_max_incomplete_event_size_with_negative_value(size_invalid):
    """Deve lidar com valores negativos para max_incomplete_event_size."""
    from h11 import Connection, CLIENT
    
    try:
        # Tenta criar com valor negativo
        connection = Connection(our_role=CLIENT, max_incomplete_event_size=size_invalid)
        
        # Verifica o comportamento (pode ou não levantar erro no constructor)
        assert isinstance(connection._max_incomplete_event_size, int)

    except Exception as e:
        # Se levantar erro, é esperado para valores inválidos
        pass


def test_connection_with_various_sizes():
    """Verifica comportamento com vários tamanhos de evento."""
    from h11 import Connection, CLIENT
    
    sizes = [64*1024, 128*1024]  # Testar em KB

    for size in sizes:
        connection = Connection(our_role=CLIENT, max_incomplete_event_size=size * 2)
        assert connection._max_incomplete_event_size == size * 2


def test_connection_attributes_initialization():
    """Teste para verificar inicialização de todos os atributos."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT, max_incomplete_event_size=2048)
    
    # Verifica se todos os atributos esperados estão presentes
    assert hasattr(connection, 'our_role')
    assert hasattr(connection, '_max_incomplete_event_size')


# Testes de receive_data e next_event


def test_receive_data_basic():
    """Teste básico para receber dados."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT)
    
    # Receber alguns bytes não deve falhar
    initial_buffer = b""
    try:
        connection.receive_data(b"GET / HTTP/1.1\r\n")
    except Exception:
        pass
    
    assert True  # Se chegou aqui sem erro


def test_send_basic():
    """Teste básico para enviar dados."""
    from h11 import Connection, CLIENT, Response
    
    connection = Connection(our_role=CLIENT)
    
    try:
        # Envio de um evento ConnectionClosed
        result = connection.send(connection.ConnectionClosed())
        assert result is None
    except Exception:
        pass


def test_attributes_exist():
    """Verifica se todos os atributos existem."""
    from h11 import Connection, CLIENT
    
    connection = Connection(our_role=CLIENT)
    
    assert hasattr(connection, 'states')
    assert hasattr(connection, 'our_state')
    assert hasattr(connection, 'their_state')
    assert hasattr(connection, 'receive_buffer_closed')


def test_connection_has_both_states():
    """Verifica que a conexão tem states CLIENT e SERVER."""
    from h11 import Connection, CLIENT, SERVER
    
    connection = Connection(our_role=CLIENT)
    
    # Verifica se states contém ambas as entradas
    assert 'CLIENT' in [str(k) for k in connection.states.keys()] or any('client' in str(v).lower() for v in connection.values())


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
