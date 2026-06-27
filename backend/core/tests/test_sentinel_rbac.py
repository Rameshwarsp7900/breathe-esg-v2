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
def setup_rbac_data(db):
    tenant = Tenant.objects.create(name="Security Corp", slug="security-corp")
    admin = User.objects.create_user(username="admin", password="password123")
    analyst = User.objects.create_user(username="analyst", password="password123")
    viewer = User.objects.create_user(username="viewer", password="password123")

    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US")

    return tenant, admin, analyst, viewer, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_rbac_data):
    tenant, _, _, viewer, record, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # This is expected to FAIL before fix (it will return 200)
    assert response.status_code == 403

@pytest.mark.django_db
def test_viewer_cannot_create_plant(api_client, setup_rbac_data):
    tenant, _, _, viewer, _, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {"code": "P2", "name": "Plant 2", "country": "DE"}
    response = api_client.post(url, data)

    # This is expected to FAIL before fix (it will return 201)
    assert response.status_code == 403

@pytest.mark.django_db
def test_viewer_cannot_delete_plant(api_client, setup_rbac_data):
    tenant, _, _, viewer, _, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
    response = api_client.delete(url)

    # This is expected to FAIL before fix (it will return 204)
    assert response.status_code == 403
