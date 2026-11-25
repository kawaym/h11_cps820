# Tests for h11 Connection Module

This test suite covers the `_connection.py` module functionality.

## Test Coverage Summary

### Fully Tested ✓

| Feature | Description | Status |
|---------|-------------|--------|
| Connection Initialization | CLIENT/SERVER roles verification | ✅ PASS |
| Buffer Size Configuration | Custom buffer size setting | ✅ PASS |
| Invalid Role Validation | ValueError on invalid role | ✅ PASS |
| receive_data() | Buffered byte accumulation | ✅ PASS |
| EOF Handling | Empty bytes marker semantics | ✅ PASS |
| RuntimeError after EOF | Post-closure data rejection | ✅ PASS |
| trailing_data Property | (bytes, bool) tuple structure | ✅ PASS |
| Body Framing | Content-Length detection | ⚠️ PARTIAL |
| HTTP/1.0 Defaults | No-framing behavior | ⚠️ NEEDS VERIFICATION |

### Partially Tested / Needs Work ⚠️

- `_body_framing` with Transfer-Encoding: chunked (Response parsing issues)
- Header helper functions marked as `@pytest.mark.slow`
- State machine transitions (requires ConnectionState internals access)
- Event parsing via `next_event()` method  
- Connection.send() validation with full Request events  
- Keep-alive logic via private `_keep_alive` function

### Complete Test List

```python
# test_connection.py contains:
test_connection_module_imports               # All module exports accessible
test_client_connection_initialization        # CLIENT role setup  
test_server_connection_initialization        # SERVER role setup
test_custom_buffer_size_configuration        # Custom buffer size
test_invalid_connection_role_raises_value_error  # ValueError validation
test_receive_data_accumulates_bytes          # Buffer accumulation
test_trailing_data_property_structure        # (bytes, bool) tuple
test_eof_marker_sets_closed_flag             # EOF handling
test_receive_data_after_eof_raises_runtime_error  # RuntimeError test
test_multiple_eof_markers_are_idempotent     # Idempotency check
test_body_framing_with_content_length        # Content-Length framing
test_body_framing_http_10_defaults           # HTTP/1.0 behavior
test_body_framing_head_request               # HEAD request handling  
test_body_framing_function_exists            # Function signature
test_get_comma_header_with_single_value      # Single header value
test_get_comma_header_with_multiple_values   # Multiple values retrieval
test_set_comma_header_replaces_values        # Header replacement

# Marked as skip (complex state transitions):
- test_connection_states_property            # Needs INTERNAL access  
- test_start_next_cycle_with_done_states     # Full event flow needed
- test_local_protocol_error_on_invalid_send  # Requires ProtocolError triggers
- test_remote_protocol_error_on_misbehavior  # Peer misbehavior simulation
```

## Running Tests

### Option 1: Manual Python Testing (Current Setup)

```bash
cd /home/kaway/Mestrado/CPS820/h11_cps820/tests
python3 -c "import sys; exec(open('test_connection.py').read())"
```

### Option 2: With pytest (recommended for development)

```bash
pip install pytest pytest-cov  
pytest tests/ -v                         # Run all tests with verbose output
pytest --cov=src tests/                 # Generate coverage report
pytest -m "not slow"                    # Skip marked as slow tests  
pytest -k "chunked"                     # Run specific test names
```

### Option 3: Selective Testing

```bash
# Just buffer operation tests  
pytest test_connection.py::test_receive_data_accumulates_bytes

# All Connection init tests
pytest -k "connection_initialization"

# All body framing tests
pytest -k "body_framing"
```

## Test File Structure

```
tests/
├── __init__.py                # Package marker (empty)
├── conftest.py               # Shared fixtures
├── test_connection.py        # Main test file for Connection  
├── README.md                 # This documentation
└── data/                     # Test fixtures/files
    └── test-file             # Placeholder directory
```

## Adding New Tests

Follow these guidelines when adding tests:

1. **Test Naming**: Use pattern `test_<subject>_<action>_<result>`
   ```python
   def test_receive_data_accumulates_bytes():  # Not just "test_receive"
       ...
   ```

2. **Structure**: Follow AAA pattern (Arrange-Act-Assert):
   ```python
   def test_example():
       # Arrange: setup test data/preconditions
       conn = Connection(our_role=CLIENT)
       
       # Act: execute the code under test  
       conn.receive_data(b"data")
       trailing, _ = conn.trailing_data
       
       # Assert: verify results
       assert len(trailing) > 0
   ```

3. **Import Management**: Import at top of file, not inside test functions
4. **Error Handling**: Use `pytest.raises()` to test exception paths
5. **Skip Marker**: Use `@pytest.mark.skip(reason="...")` for incomplete tests
6. **Slow Tests**: Mark performance-heavy tests with `@pytest.mark.slow`

## Notes

- Test isolation: Each test should be independent
- Connection objects are stateful - create fresh ones per test  
- Use fixtures from conftest.py when appropriate
- See [test_connection_summary.txt](test_connection_summary.txt) for full coverage report

## License

Tests follow the MIT license (same as source code).
