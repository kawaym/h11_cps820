import h11

from h11 import ProducerConsumer
from h11._recevie import ReceiveBuffer

def test_buffer_oversizing_handling():
    """Testar como lidar com dados além do buffer"""
    pc = h11.ProducerConsumer()
    conn = h11.Connection(producer_consumer=pc)
    
    # Enviar dados grandes em partes (simula chunks)
    chunk_size = 5000
    large_data = b"chunk" * chunk_size
    
    events, status = conn.receive_with_info(pc, large_data)
    assert len(events) > 0
    
    