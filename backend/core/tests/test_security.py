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
def setup_security_data(db):
    tenant = Tenant.objects.create(name="Security Corp", slug="sec-corp")
    admin_user = User.objects.create_user(username="admin_user", password="password123")
    viewer_user = User.objects.create_user(username="viewer_user", password="password123")

    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US")

    return tenant, admin_user, viewer_user, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_security_data):
    tenant, _, viewer_user, record, _ = setup_security_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Currently it might return 200 because of missing RBAC
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_security_data):
    tenant, _, viewer_user, _, _ = setup_security_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {"code": "P2", "name": "Plant 2", "country": "DE"}
    response = api_client.post(url, data)

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_exception_handler_masks_500(api_client, setup_security_data):
    tenant, admin_user, _, _, _ = setup_security_data
    api_client.force_authenticate(user=admin_user)

    # Trigger a 500 error by calling an action that doesn't exist or similar
    # Or just mock a view to raise an exception
    from unittest.mock import patch
    from core.views import EmissionRecordViewSet

    with patch.object(EmissionRecordViewSet, 'get_queryset', side_effect=Exception("Database connection failed!")):
        url = f'/api/tenants/{tenant.slug}/records/'
        response = api_client.get(url)

        assert response.status_code == 500
        assert response.data['error'] == 'Internal server error'
        # In production (DEBUG=False), we shouldn't see "Database connection failed!"
        # But we need to make sure our handler is doing it correctly.
        assert 'Database connection failed!' not in response.data.get('detail', '')
