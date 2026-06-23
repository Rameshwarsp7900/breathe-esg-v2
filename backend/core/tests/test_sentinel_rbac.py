import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_rbac_data(db):
    tenant = Tenant.objects.create(name="Sentinel Corp", slug="sentinel-corp")

    admin = User.objects.create_user(username="admin", password="password123")
    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")

    analyst = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")

    viewer = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P01", name="Primary Plant", country="US")

    return tenant, admin, analyst, viewer, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_rbac_data):
    tenant, _, _, viewer, record, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # This is EXPECTED TO FAIL (current behavior is 200)
    # We want it to be 403
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_rbac_data):
    tenant, _, _, viewer, _, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {"code": "P02", "name": "Secondary Plant", "country": "DE"}
    response = api_client.post(url, data)

    # This is EXPECTED TO FAIL (current behavior is 201)
    # We want it to be 403
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_rbac_data):
    tenant, _, _, viewer, record, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    data = {"raw_quantity": 500.0}
    response = api_client.patch(url, data)

    # This is EXPECTED TO FAIL (current behavior is 200)
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_analyst_can_approve_record(api_client, setup_rbac_data):
    tenant, _, analyst, _, record, _ = setup_rbac_data
    api_client.force_authenticate(user=analyst)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_200_OK
    record.refresh_from_db()
    assert record.status == 'approved'
