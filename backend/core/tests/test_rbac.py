import pytest
import io
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_rbac_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    viewer = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    analyst = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    return tenant, viewer, analyst, record

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_rbac_data):
    tenant, viewer, _, record = setup_rbac_data
    api_client.force_authenticate(user=viewer)
    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_rbac_data):
    tenant, viewer, _, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)
    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'P1', 'name': 'Plant 1', 'country': 'US'})
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_ingest_file(api_client, setup_rbac_data):
    tenant, viewer, _, _ = setup_rbac_data
    api_client.force_authenticate(user=viewer)
    csv_content = "header\ndata"
    file = io.BytesIO(csv_content.encode('utf-8'))
    file.name = 'test.csv'
    url = f'/api/tenants/{tenant.slug}/ingest/sap_fuel/'
    response = api_client.post(url, {'file': file}, format='multipart')
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_analyst_can_approve_record(api_client, setup_rbac_data):
    tenant, _, analyst, record = setup_rbac_data
    api_client.force_authenticate(user=analyst)
    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)
    assert response.status_code == status.HTTP_200_OK
    record.refresh_from_db()
    assert record.status == 'approved'
