import pytest
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_rbac_data(db):
    tenant = Tenant.objects.create(name="Secure Corp", slug="secure-corp")

    admin = User.objects.create_user(username="admin", password="password123")
    TenantMembership.objects.create(user=admin, tenant=tenant, role="admin")

    analyst = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=analyst, tenant=tenant, role="analyst")

    viewer = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P001", name="Plant 1", country="US")

    return tenant, admin, analyst, viewer, record, plant

@pytest.mark.django_db
class TestRBAC:
    def test_viewer_cannot_approve_record(self, api_client, setup_rbac_data):
        tenant, _, _, viewer, record, _ = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_delete_plant_code(self, api_client, setup_rbac_data):
        tenant, _, _, viewer, _, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
        response = api_client.delete(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_analyst_can_approve_record(self, api_client, setup_rbac_data):
        tenant, _, analyst, _, record, _ = setup_rbac_data
        api_client.force_authenticate(user=analyst)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        assert response.status_code == status.HTTP_200_OK
