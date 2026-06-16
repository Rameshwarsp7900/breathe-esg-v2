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
def setup_users(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    admin_user = User.objects.create_user(username="admin", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    viewer_user = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    return tenant, admin_user, viewer_user

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_users):
    tenant, admin_user, viewer_user = setup_users

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    api_client.force_authenticate(user=viewer_user)
    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # This should be 403 Forbidden if RBAC is correctly implemented
    # But currently it might be 200 OK because of the bug
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_users):
    tenant, admin_user, viewer_user = setup_users

    api_client.force_authenticate(user=viewer_user)
    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {
        "code": "NEW",
        "name": "New Plant",
        "country": "US"
    }
    response = api_client.post(url, data)

    assert response.status_code == status.HTTP_403_FORBIDDEN
