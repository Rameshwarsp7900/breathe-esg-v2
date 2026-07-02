import pytest
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_data(db):
    tenant = Tenant.objects.create(name="Secure Corp", slug="secure-corp")
    viewer = User.objects.create_user(username="viewer", password="password123")
    analyst = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P001", name="Plant 1", country="US")

    return tenant, viewer, analyst, record, plant

@pytest.mark.django_db
class TestViewerRBAC:
    def test_viewer_cannot_approve_record(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        # Current implementation might return 200 or 400, but we want 403
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_create_plant_code(self, api_client, setup_data):
        tenant, viewer, _, _, _ = setup_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/plants/'
        response = api_client.post(url, {'code': 'P002', 'name': 'Plant 2', 'country': 'DE'})

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_delete_plant_code(self, api_client, setup_data):
        tenant, viewer, _, _, plant = setup_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
        response = api_client.delete(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_use_chatbot(self, api_client, setup_data):
        tenant, viewer, _, _, _ = setup_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/chat/'
        response = api_client.post(url, {'message': 'Hello'})

        assert response.status_code == status.HTTP_403_FORBIDDEN
