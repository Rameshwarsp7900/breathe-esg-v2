import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

@pytest.fixture
def api_client():
    return APIClient()

@pytest.mark.django_db
def test_login_rate_limiting(api_client):
    url = reverse('login_view')
    payload = {'username': 'testuser', 'password': 'wrongpassword'}

    # We attempt 10 logins. Since rate limiting is set to 5/min, it should return 429 after 5 attempts.

    responses = []
    for _ in range(10):
        responses.append(api_client.post(url, payload))

    status_codes = [r.status_code for r in responses]
    assert status.HTTP_429_TOO_MANY_REQUESTS in status_codes
