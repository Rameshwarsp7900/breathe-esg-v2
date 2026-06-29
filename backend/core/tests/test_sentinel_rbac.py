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

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US")

    return tenant, admin_user, analyst_user, viewer_user, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert 'Role \'viewer\' cannot perform this action.' in str(response.data.get('error'))

@pytest.mark.django_db
def test_analyst_can_approve_record(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=analyst)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_200_OK
    record.refresh_from_db()
    assert record.status == 'approved'

@pytest.mark.django_db
def test_viewer_cannot_edit_plant(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
    response = api_client.patch(url, {'name': 'New Name'})

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_analyst_can_edit_plant(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=analyst)

    url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
    response = api_client.patch(url, {'name': 'New Name'})

    assert response.status_code == status.HTTP_200_OK
    plant.refresh_from_db()
    assert plant.name == 'New Name'

@pytest.mark.django_db
def test_viewer_cannot_upload_data(api_client, setup_rbac_data):
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/ingest/sap_fuel/'
    response = api_client.post(url, {'file': 'some content'}) # Mocking file

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_exception_masking_debug_false(api_client, setup_rbac_data, settings):
    settings.DEBUG = False
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=admin)

    from unittest.mock import patch
    # Using docs_view as it doesn't have local catch-all
    with patch('os.path.exists', side_effect=Exception("File system error!")):
        url = '/api/docs/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.data['detail'] == "A server error occurred."
        assert "File system error!" not in response.data['detail']

@pytest.mark.django_db
def test_exception_not_masked_debug_true(api_client, setup_rbac_data, settings):
    settings.DEBUG = True
    tenant, admin, analyst, viewer, record, plant = setup_rbac_data
    api_client.force_authenticate(user=admin)

    from unittest.mock import patch
    with patch('os.path.exists', side_effect=Exception("File system error!")):
        url = '/api/docs/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.data['detail'] == "File system error!"
