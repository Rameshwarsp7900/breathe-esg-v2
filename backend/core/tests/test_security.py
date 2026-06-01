import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord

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
    return tenant, user, record

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_viewer):
    tenant, user, record = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Currently it might return 200, but it should be 403
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_viewer):
    tenant, user, record = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    response = api_client.patch(url, {'raw_quantity': 500.0})

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_viewer):
    tenant, user, _ = setup_viewer
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'NEW', 'name': 'New Plant', 'country': 'US'})

    assert response.status_code == status.HTTP_403_FORBIDDEN
