import pytest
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
    admin_user = User.objects.create_user(username="admin", password="password123")
    analyst_user = User.objects.create_user(username="analyst", password="password123")
    viewer_user = User.objects.create_user(username="viewer", password="password123")

    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")
    TenantMembership.objects.create(user=analyst_user, tenant=tenant, role="analyst")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P100", name="Plant 100", country="DE")

    return tenant, admin_user, analyst_user, viewer_user, record, plant

@pytest.mark.django_db
class TestRBAC:
    def test_viewer_cannot_approve_record(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        record.refresh_from_db()
        assert record.status == 'pending_review'

    def test_analyst_can_approve_record(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=analyst)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        assert response.status_code == status.HTTP_200_OK
        record.refresh_from_db()
        assert record.status == 'approved'

    def test_viewer_cannot_flag_record(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/flag/'
        response = api_client.post(url, {'codes': ['outlier_value'], 'notes': 'Too high'})

        assert response.status_code == status.HTTP_403_FORBIDDEN
        record.refresh_from_db()
        assert record.status == 'pending_review'

    def test_viewer_cannot_reject_record(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/reject/'
        response = api_client.post(url, {'notes': 'Bad data'})

        assert response.status_code == status.HTTP_403_FORBIDDEN
        record.refresh_from_db()
        assert record.status == 'pending_review'

    def test_viewer_cannot_lock_record(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        record.status = 'approved'
        record.save()
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/lock/'
        response = api_client.post(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        record.refresh_from_db()
        assert record.status == 'approved'

    def test_viewer_cannot_edit_record(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
        response = api_client.patch(url, {'raw_quantity': 500.0})

        assert response.status_code == status.HTTP_403_FORBIDDEN
        record.refresh_from_db()
        assert record.raw_quantity != 500.0

    def test_viewer_cannot_bulk_approve(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/bulk_approve/'
        response = api_client.post(url, {'ids': [str(record.id)]})

        assert response.status_code == status.HTTP_403_FORBIDDEN
        record.refresh_from_db()
        assert record.status == 'pending_review'

    def test_viewer_cannot_create_plant(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/plants/'
        response = api_client.post(url, {'code': 'P200', 'name': 'Plant 200', 'country': 'FR'})

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert PlantCode.objects.filter(code='P200').count() == 0

    def test_viewer_cannot_delete_plant(self, api_client, setup_rbac_data):
        tenant, admin, analyst, viewer, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
        response = api_client.delete(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert PlantCode.objects.filter(id=plant.id).exists()
