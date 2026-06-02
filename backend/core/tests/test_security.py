import pytest
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, PlantCode, EmissionRecord, IngestionBatch

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_security_data(db):
    tenant = Tenant.objects.create(name="Secure Corp", slug="secure-corp")
    admin = User.objects.create_user(username="admin", password="password123")
    analyst = User.objects.create_user(username="analyst", password="password123")
    viewer = User.objects.create_user(username="viewer", password="password123")

    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    return tenant, admin, analyst, viewer, plant, record

@pytest.mark.django_db
def test_viewer_cannot_delete_plant(api_client, setup_security_data):
    tenant, admin, analyst, viewer, plant, record = setup_security_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
    response = api_client.delete(url)

    # If this passes (204), it's a security vulnerability!
    # It should be 403 Forbidden.
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_security_data):
    tenant, admin, analyst, viewer, plant, record = setup_security_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_403_FORBIDDEN
