import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.decorators import api_view
from rest_framework.response import Response

@pytest.fixture
def api_client():
    return APIClient()

@pytest.mark.django_db
def test_login_rate_limiting(api_client):
    url = '/api/auth/login/'
    data = {'username': 'testuser', 'password': 'password123'}

    # 5 requests should be fine
    for _ in range(5):
        response = api_client.post(url, data)
        assert response.status_code != status.HTTP_429_TOO_MANY_REQUESTS

    # 6th request should be throttled
    response = api_client.post(url, data)
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS

@api_view(['GET'])
def raising_view(request):
    raise Exception("Secret internal error message")

@pytest.mark.django_db
def test_exception_leakage(api_client, rf):
    from core.utils import custom_exception_handler

    # We simulate an unhandled exception by calling the handler directly with a None response
    exc = Exception("Secret internal error message")
    context = {'view': 'test_view'}

    response = custom_exception_handler(exc, context)

    assert response.status_code == 500
    assert response.data['error'] == 'Internal server error'
    assert "Secret internal error message" not in response.data['detail']
    assert response.data['detail'] == 'An unexpected error occurred on the server.'
