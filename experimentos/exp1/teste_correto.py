#!/usr/bin/env python3
"""Testar o fluxo correto do h11 para parsear requests."""

import h11

print("=== Testando com our_role=h11.SERVER ===\n")

# Criamos como SERVER - esperamos receber req de CLIENT peer
conn = h11.Connection(our_role=h11.SERVER)
print(f"Initial: conn.our_role={conn.our_role}, their_role={conn.their_role}")

request_data = b"GET / HTTP/1.1\r\nHost: example.com\r\nConnection: close\r\n\r\n"
conn.receive_data(request_data)

event = conn.next_event()
print(f"\nParsed event type: {type(event).__name__}")
if hasattr(event, 'method'):
    print(f"  method={event.method.decode()}")
    print(f"  target={event.target.decode()}")
    if event.headers:
        headers_dict = dict(event.headers)
        print(f"  host header={headers_dict.get(b'host')}")

print("\n=== SUCCESS! ===")
