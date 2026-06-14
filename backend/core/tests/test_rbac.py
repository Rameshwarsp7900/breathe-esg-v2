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
def rbac_setup(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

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

    return {
        'tenant': tenant,
        'admin': admin,
        'analyst': analyst,
        'viewer': viewer,
        'record': record,
        'batch': batch,
        'plant': plant
    }

@pytest.mark.django_db
class TestRBAC:
    def test_viewer_cannot_approve(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/records/{rbac_setup['record'].id}/approve/"
        response = api_client.post(url)
        assert response.status_code == 403

    def test_analyst_can_approve(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['analyst'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/records/{rbac_setup['record'].id}/approve/"
        response = api_client.post(url)
        assert response.status_code == 200

    def test_viewer_cannot_reject(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/records/{rbac_setup['record'].id}/reject/"
        response = api_client.post(url, {'notes': 'Rejected'})
        assert response.status_code == 403

    def test_viewer_cannot_flag(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/records/{rbac_setup['record'].id}/flag/"
        response = api_client.post(url, {'codes': ['outlier_value']})
        assert response.status_code == 403

    def test_viewer_cannot_bulk_approve(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/records/bulk_approve/"
        response = api_client.post(url, {'ids': [str(rbac_setup['record'].id)]}, format='json')
        assert response.status_code == 403

    def test_viewer_cannot_edit_record(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/records/{rbac_setup['record'].id}/edit/"
        response = api_client.patch(url, {'raw_quantity': 500.0})
        assert response.status_code == 403

    def test_viewer_cannot_create_plant(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/plants/"
        response = api_client.post(url, {'code': 'P002', 'name': 'Plant 2', 'country': 'DE'})
        assert response.status_code == 403

    def test_viewer_cannot_delete_plant(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/plants/{rbac_setup['plant'].id}/"
        response = api_client.delete(url)
        assert response.status_code == 403

    def test_viewer_cannot_ingest_file(self, api_client, rbac_setup):
        api_client.force_authenticate(user=rbac_setup['viewer'])
        url = f"/api/tenants/{rbac_setup['tenant'].slug}/ingest/sap_fuel/"
        import io
        file = io.BytesIO(b"dummy content")
        file.name = "test.csv"
        response = api_client.post(url, {'file': file}, format='multipart')
        assert response.status_code == 403
