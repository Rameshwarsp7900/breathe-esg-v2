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
def setup_viewer(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")
    viewer_user = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    # Also create an analyst for comparison
    analyst_user = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=analyst_user, tenant=tenant, role="analyst")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    return tenant, viewer_user, analyst_user, record

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_viewer):
    tenant, viewer, analyst, record = setup_viewer
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Currently it might return 200 because of the bug
    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.status == 'pending_review'

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_viewer):
    tenant, viewer, analyst, record = setup_viewer
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/plants/'
    data = {
        "code": "NEW",
        "name": "New Plant",
        "country": "US"
    }
    response = api_client.post(url, data)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert PlantCode.objects.filter(code="NEW").count() == 0

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_viewer):
    tenant, viewer, analyst, record = setup_viewer
    api_client.force_authenticate(user=viewer)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    response = api_client.patch(url, {'raw_quantity': 999})

    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.raw_quantity != 999
