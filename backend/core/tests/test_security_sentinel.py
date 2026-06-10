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
def setup_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    admin = User.objects.create_user(username="admin", password="password123")
    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")

    viewer = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    return tenant, admin, viewer, record

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_data):
    tenant, admin, viewer, record = setup_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.status == 'pending_review'

@pytest.mark.django_db
def test_viewer_cannot_reject_record(api_client, setup_data):
    tenant, admin, viewer, record = setup_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/reject/'
    response = api_client.post(url, {'notes': 'Rejecting as viewer'})

    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.status == 'pending_review'

@pytest.mark.django_db
def test_viewer_cannot_bulk_approve(api_client, setup_data):
    tenant, admin, viewer, record = setup_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/bulk_approve/'
    response = api_client.post(url, {'ids': [str(record.id)]}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_data):
    tenant, admin, viewer, record = setup_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    response = api_client.patch(url, {'raw_quantity': 999}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.raw_quantity != 999
