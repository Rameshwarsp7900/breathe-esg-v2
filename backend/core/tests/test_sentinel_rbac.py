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
def setup_viewer_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")
    viewer = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="DE")

    return tenant, viewer, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_viewer_data):
    tenant, viewer, record, plant = setup_viewer_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Currently this might return 400 or 200 because EmissionRecord.approve doesn't check role
    # but the ViewSet action also doesn't check role.
    # If it fails with 403, then it's already protected.
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant(api_client, setup_viewer_data):
    tenant, viewer, record, plant = setup_viewer_data
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'P2', 'name': 'Plant 2', 'country': 'US'})

    assert response.status_code == status.HTTP_403_FORBIDDEN
