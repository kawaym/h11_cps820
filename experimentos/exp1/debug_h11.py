#!/usr/bin/env python3
"""Debug script to understand h11 connection flow."""
import h11

print("=== Understanding h11 Connection Roles ===\n")

# Criar conexão como CLIENT - isso é para RECEBER e PARSEAR requisições
print("Creating connection with our_role=CLIENT:")
conn = h11.Connection(our_role=h11.CLIENT)
print(f"  conn.our_role = {conn.our_role}")
print(f"conn.their_role = {conn.their_role}")
print(f"conn.our_state = {conn.our_state}")
print(f"conn.their_state = {conn.their_state}")
print()

# Olhando no README e código, quando recebemos data via receive_data():
# o reader é selecionado baseado na conexão's state machine current states...
# Vou verificar qual reader está sendo usado:

from h11._connection import READERS
print(f"READERS keys: {list(READERS.keys())}")
print()

# Testar parseando uma requisição simples
print("=== Testing request parsing ===")
request_data = b"GET / HTTP/1.1\r\nHost: example.com\r\nConnection: close\r\n\r\n"
conn.receive_data(request_data)

print(f"After receive_data:")
print(f"  their_state={conn.their_state}")
print(f"our_state={conn.our_state}")

event = conn.next_event()
print(f"\nParsed event: {type(event).__name__}")

# Checar campos
if hasattr(event, 'method'):
    print(f"  method={event.method.decode()}")
    print(f"  target={event.target.decode()}")
    print(f"  http_version={event.http_version.decode()}")
    if event.headers:
        headers_dict = dict(event.headers)
        print(f"  headers['host']={headers_dict.get(b'host')}")

print("\n=== SUCCESS! Request parsing works! ===")
