import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_viewer(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")
    user = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )
    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="DE")

    return tenant, user, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_viewer):
    tenant, user, record, _ = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # This currently FAILS (returns 200) because there's no role check
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_bulk_approve(api_client, setup_viewer):
    tenant, user, record, _ = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/records/bulk_approve/'
    response = api_client.post(url, {'ids': [str(record.id)]}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_viewer):
    tenant, user, record, _ = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    response = api_client.patch(url, {'raw_quantity': 999}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant(api_client, setup_viewer):
    tenant, user, _, _ = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'P2', 'name': 'Plant 2', 'country': 'US'}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_access_chatbot(api_client, setup_viewer):
    tenant, user, _, _ = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/chat/'
    response = api_client.post(url, {'message': 'Tell me about my emissions'}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN
