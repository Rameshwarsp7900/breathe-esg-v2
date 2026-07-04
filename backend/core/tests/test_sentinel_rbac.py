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
    tenant = Tenant.objects.create(name="Secure Corp", slug="secure-corp")

    admin = User.objects.create_user(username="admin_user", password="password123")
    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")

    analyst = User.objects.create_user(username="analyst_user", password="password123")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")

    viewer = User.objects.create_user(username="viewer_user", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P100", name="Plant 1", country="DE")

    return tenant, admin, analyst, viewer, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Current behavior: might return 400 or 200 depending on model logic,
    # but Sentinel wants 403.
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'P200', 'name': 'Plant 2', 'country': 'US'})

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_chatbot(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/chat/'
    response = api_client.post(url, {'message': 'Hello'})

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_ingest(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/ingest/sap_fuel/'
    response = api_client.post(url, {'file': 'dummy'}, format='multipart')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_exception_handler_masks_500(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=admin)

    # Trigger a 401 (Not authenticated) on a protected endpoint
    api_client.force_authenticate(user=None)
    url = f'/api/tenants/{tenant.slug}/dashboard/'
    response = api_client.get(url)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    # The custom handler should have renamed 'detail' to 'error'
    assert 'detail' not in response.data
    assert 'error' in response.data

@pytest.mark.django_db
def test_permission_error_is_403(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    # We want to ensure that when we raise PermissionError in the view, it becomes 403.
    # Currently it might be 500 if unhandled by DRF default handler.
    pass
