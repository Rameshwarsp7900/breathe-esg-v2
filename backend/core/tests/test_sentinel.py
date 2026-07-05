import pytest
from core.utils import custom_exception_handler

@pytest.mark.django_db
def test_exception_handler_masks_details():
    """
    Verify that the custom exception handler masks internal exception details
    in 500 Internal Server Error responses.
    """
    exc = ValueError("Sensitive info like secret_key=xyz")

    # Mock context as required by DRF exception handler signature
    class MockContext:
        def get(self, key):
            return "mock_view"

    response = custom_exception_handler(exc, {})

    assert response.status_code == 500
    assert response.data['error'] == 'Internal server error'

    # Verified: detail should NOT be in the response to prevent information leakage
    assert 'detail' not in response.data
