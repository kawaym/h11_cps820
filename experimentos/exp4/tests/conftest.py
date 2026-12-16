"""
Shared test fixtures for h11 module tests.

This is where you add custom fixtures that can be imported by any
test file in this test suite.

Note: Connection objects are stateful and difficult to reset between tests.
To maintain test isolation, create new Connection instances within each test
function rather than relying on fixtures to manage them.
"""

import tempfile
from pathlib import Path
from src._state import IDLE, CLIENT, SERVER, ERROR, CLOSED, DONE


# =============================================================================
# Temporary Directory Setup
# =============================================================================

@pytest.fixture(scope="session")
def tmp_path():
    from tempfile import mkdtemp
    
    _tmp = mkdtemp(prefix="h11_test_tmp_")
    return Path(_tmp)

# Test helper constants
TEST_TIMEOUT = 5.0  
MINIMAL_HTTP_RESPONSE = (
    b"HTTP/1.0 200 OK\r\n"
    b"Connection: close\r\n" 
    b"\r\n"

# HTTP versions for testing
HTTP_1_0 = "1.0"
HTTP_1_1 = "1.1"


# =============================================================================
# Note on Connection State Testing
# =============================================================================

"""
Connection objects maintain internal state that changes during normal operation.
To test specific states, consider:

1. Creating fresh Connection instances for each test
2. Using pytest.mark.skip for complex state transitions  
3. Mocking ConnectionState internals if deeper access is needed
4. Documenting known test gaps and their requirements
"""
