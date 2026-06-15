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
    tenant = Tenant.objects.create(name="Security Test Corp", slug="sec-corp")

    admin_user = User.objects.create_user(username="admin_user", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    viewer_user = User.objects.create_user(username="viewer_user", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    return tenant, admin_user, viewer_user, record

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_rbac_data):
    tenant, admin_user, viewer_user, record = setup_rbac_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Currently, this MIGHT succeed because approve action doesn't check role explicitly
    # or it might fail if record.approve(request.user) has checks I missed.
    # Actually record.approve(request.user) doesn't check role either.

    # We WANT it to be 403 Forbidden
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_rbac_data):
    tenant, admin_user, viewer_user, record = setup_rbac_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {
        "code": "NEW-PLANT",
        "name": "New Plant",
        "country": "US"
    }
    response = api_client.post(url, data)

    # Currently this succeeds because perform_create only gets tenant membership without role check
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_rbac_data):
    tenant, admin_user, viewer_user, record = setup_rbac_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    data = {"raw_quantity": 999.0}
    response = api_client.patch(url, data, format='json')

    # Currently this succeeds
    assert response.status_code == status.HTTP_403_FORBIDDEN
