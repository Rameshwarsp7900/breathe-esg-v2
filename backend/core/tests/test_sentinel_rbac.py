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
def rbac_data(db):
    tenant = Tenant.objects.create(name="RBAC Corp", slug="rbac-corp")
    admin = User.objects.create_user(username="admin_user", password="password123")
    analyst = User.objects.create_user(username="analyst_user", password="password123")
    viewer = User.objects.create_user(username="viewer_user", password="password123")

    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    return tenant, admin, analyst, viewer, record

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, rbac_data):
    tenant, admin, analyst, viewer, record = rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Expected: 403 Forbidden, Current: Likely 200 OK
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, rbac_data):
    tenant, admin, analyst, viewer, record = rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {"code": "P1", "name": "Plant 1", "country": "US"}
    response = api_client.post(url, data)

    assert response.status_code == status.HTTP_403_FORBIDDEN
