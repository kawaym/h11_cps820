# h11 Connection Test Suite

## Overview

This directory contains unit tests for the `h11.Connection` class. The tests verify proper implementation of the HTTP/1.1 protocol state machine as defined in the codebase.

---

## Tests Structure

```
tests/test_connection_client_basic.py  <- Client-side basic tests (4 classes, 20+ tests)
tests/test_connection_server_basic.py  <- Server-side test cases (to be created)
tests/test_connection_advanced.py      <- Advanced scenarios (pipelining, edge cases)
tests/test_integration.py             <- Asyncio socket mock integration tests
```

---

## Current Coverage

### File: `test_connection_client_basic.py`

#### Test Categories:

1. **Simple Request/Response Cycles**
   - GET request with 200 OK response
   - HEAD request handling
   - Content-Length response body parsing
   - Chunked Transfer-Encoding handling

2. **Connection Lifecycle**
   - `start_next_cycle()` resets both roles to IDLE
   - Multiple cycles on same connection (keep-alive)
   - Connection closure with explicit `ConnectionClosed` event
   - `receive_data(b"")` EOF handling (idempotent)

3. **State Machine Properties**
   - `states` property returns dict with both roles
   - `our_state` / `their_state` match current states
   - `their_http_version` updates correctly after Request parsing
   - Initial states correct on Connection construction

4. **Error Handling**
   - `LocalProtocolError` from invalid send() calls transitions our_role → ERROR
   - `RemoteProtocolError` from malformed responses transitions their_state → ERROR

5. **Host Header Validation** (RFC 7230 compliance)
   - HTTP/1.1 requires Host header
   - Multiple Host headers rejected
   - Missing Host header on H1.1 raises error

---

## Running Tests

### Requirements

```bash
# Install testing tools
pip install pytest pytest-cov

# Install h11 in development mode (if not already installed)
cd /home/kaway/Mestrado/CPS820/h11_cps820
python3 -m pip install -e .[test]

# Run tests
pytest tests/test_connection_client_basic.py -v
```

### Expected Output

```bash
pytest tests/test_connection_client_basic.py -v
============================= test session starts ==============================
tests/test_connection_client_basic.py .........                          # Basic GET/HEAD
..                              # Keep-alive
...                             # Connection closed behavior
```

---

## Test Organization

| Class | Description | Number of Tests |
|-------|-------------|-----------------|
| `TestSimpleGETRequest` | Simple get/HEAD response cycles | 2 |
| `TestKeepAliveCycle` | Connection reuse and lifecycle | 3 |
| `TestConnectionClosedEvent` | Connection closing scenarios | 2 |
| `TestBasicStatesProperty` | State machine property verification | 4 |
| `TestErrorStateTransition` | Error handling and ERROR state | 2 |
| `TestBodyFramingMechanisms` | Content-Length vs chunked framing | 2 |
| `TestHostHeaderValidation` | RFC 7230 Host header compliance | 2 |
| `TestStateTransitions` | State machine transition correctness | 2 |
| `***IntegrationPlaceholders***` | For async socket testing | 1 |

**Total: ~19 completed tests + integration test placeholders**

---

## Limitations & Integration Tests Needed

Some behaviors (like `NeedData`, `Paused`) require mocking a real or simulated socket stream. These are marked as "integration tests" and would use:

- `asyncio` with mock sockets (`unittest.mock.AsyncMock`)
- An `aiohttp` server to simulate the peer
- Or `pytest-mock` for dependency injection of read/write callbacks

See `tests/test_integration.py` (to be created) for these.

---

## Test Code Quality Checklist

✅ Each test has a descriptive docstring  
✅ Tests are isolated (no shared state between them, new Connection per test)  
✅ Edge cases covered (EOF multiple times, empty bodies, etc.)  
✅ Error paths tested (protocol errors → ERROR state)  
✅ State machine invariants checked (states match expected values after each transition)  

---

## Adding New Tests

When adding tests:
1. Create a new `test_*_client.py` or add to existing class
2. Ensure each test starts with a fresh `Connection()` object
3. Test one behavior per assert statement
4. Use clear docstrings explaining what condition is being verified

---

## Future Work

### Priority 1: Server-Side Tests
```python
# tests/test_connection_server_basic.py
class TestSimpleServerResponse:
    """Server receives request, sends Response."""
    
    def test_server_handles_404(self):
        # Setup server, receive GET /nonexistent
        # Verify error response sent and connection closed
```

### Priority 2: Advanced Scenarios  
```python
# tests/test_connection_advanced.py
class TestPipelining:
    """Multiple requests/responses without closing."""
    
class TestUpgradeProtocol:
    """101 Switching Protocols, CONNECT switch scenarios."""
```

### Priority 3: Concurrency Tests (Optional)
- Verify state machine is thread-safe where it needs to be  
- Race conditions in receive_data / next_event ordering  

---

## Summary

These basic tests cover the core client-side functionality of the HTTP/1.1 state machine as implemented in `h11`. When run successfully, they provide confidence that:
- Requests and responses are properly parsed/written
- State transitions happen on correct conditions  
- Keep-alive behavior is correct  
- Error handling transitions to ERROR appropriately  
- RFC 7230 compliance for headers like Host

Once pytest is available in the environment, run:
```bash
pytest tests/test_connection_client_basic.py -v --tb=short
```
