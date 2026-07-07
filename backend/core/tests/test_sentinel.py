import pytest
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from unittest.mock import patch, PropertyMock
from core.models import Tenant, TenantMembership

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")
    user = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=user, tenant=tenant, role="analyst")
    return tenant, user

@pytest.mark.django_db
def test_chatbot_view_leaks_exception(api_client, setup_data):
    tenant, user = setup_data
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/chat/'

    # Mocking something inside chatbot_view to raise an exception
    with patch('core.views.EmissionRecord.objects.filter') as mocked_filter:
        mocked_filter.side_effect = Exception("Sensitive internal database error message")
        response = api_client.post(url, {'message': 'hello'})

        assert response.status_code == 500
        assert 'error' in response.data
        # Leak is fixed: detail field should be missing
        assert 'detail' not in response.data

@pytest.mark.django_db
def test_global_handler_leaks_exception(api_client, setup_data):
    tenant, user = setup_data
    api_client.force_authenticate(user=user)

    # Using me_view as it's simple, and mocking UserSerializer to fail
    url = '/api/auth/me/'
    with patch('core.serializers.UserSerializer.data', new_callable=PropertyMock) as mocked_data:
        mocked_data.side_effect = Exception("Unexpected serialization error")
        response = api_client.get(url)

        assert response.status_code == 500
        assert 'error' in response.data
        # Leak is fixed: detail field should be missing
        assert 'detail' not in response.data
