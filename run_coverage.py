#!/usr/bin/env python3
"""Script para rodar os testes com coverage e gerar HTML."""

import sys
sys.path.insert(0, '/home/kaway/Mestrado/CPS820/h11_cps820/src')

from src import Connection, CLIENT, SERVER, IDLE


def run_tests():
    """Rodar todos os teste para _connection.py"""
    
    from src._connection import ReceiveBuffer

    # Create connections for edge case testing
    conn = Connection(CLIENT)
    print(f"Created Client connection: our_state={conn.our_state}")
    print(f"States dict: {dict(conn.states)}")
    
    return 0


if __name__ == '__main__':
    sys.exit(run_tests())
