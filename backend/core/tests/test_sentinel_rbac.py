import pytest
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, EmissionRecord, IngestionBatch, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_rbac_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    admin_user = User.objects.create_user(username="admin_user", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    analyst_user = User.objects.create_user(username="analyst_user", password="password123")
    TenantMembership.objects.create(user=analyst_user, tenant=tenant, role="analyst")

    viewer_user = User.objects.create_user(username="viewer_user", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P001", name="Plant 1", country="US")

    return tenant, admin_user, analyst_user, viewer_user, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # This should fail with 403, but currently it might succeed or return something else
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    response = api_client.patch(url, {'raw_quantity': 500})

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'P002', 'name': 'New Plant', 'country': 'DE'})

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_analyst_can_approve(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=analyst)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_200_OK
    record.refresh_from_db()
    assert record.status == 'approved'
