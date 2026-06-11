import pytest
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, EmissionRecord, IngestionBatch, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_users(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    admin_user = User.objects.create_user(username="admin", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    viewer_user = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    return tenant, admin_user, viewer_user

def create_record(tenant):
    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    return EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

@pytest.mark.django_db
class TestViewerRestrictions:
    """
    Tests that 'viewer' role is restricted from sensitive write operations.
    These tests currently FAIL (returning 200/201/204) and should be updated
    to expect 403 Forbidden after the fix is implemented.
    """

    def test_viewer_cannot_approve(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        record = create_record(tenant)
        api_client.force_authenticate(user=viewer)

        response = api_client.post(f'/api/tenants/{tenant.slug}/records/{record.id}/approve/')
        # After fix, this should be status.HTTP_403_FORBIDDEN
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_flag(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        record = create_record(tenant)
        api_client.force_authenticate(user=viewer)

        response = api_client.post(f'/api/tenants/{tenant.slug}/records/{record.id}/flag/',
                                  {'codes': ['outlier_value'], 'notes': 'suspicious'})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_reject(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        record = create_record(tenant)
        api_client.force_authenticate(user=viewer)

        response = api_client.post(f'/api/tenants/{tenant.slug}/records/{record.id}/reject/', {'notes': 'bad data'})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_edit(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        record = create_record(tenant)
        api_client.force_authenticate(user=viewer)

        response = api_client.patch(f'/api/tenants/{tenant.slug}/records/{record.id}/edit/', {'raw_quantity': 500.0})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_bulk_approve(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        record = create_record(tenant)
        api_client.force_authenticate(user=viewer)

        response = api_client.post(f'/api/tenants/{tenant.slug}/records/bulk_approve/', {'ids': [str(record.id)]}, format='json')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_bulk_reject(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        record = create_record(tenant)
        api_client.force_authenticate(user=viewer)

        response = api_client.post(f'/api/tenants/{tenant.slug}/records/bulk_reject/', {'ids': [str(record.id)]}, format='json')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_create_plant(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        api_client.force_authenticate(user=viewer)

        response = api_client.post(f'/api/tenants/{tenant.slug}/plants/', {
            'code': 'P1', 'name': 'Plant One', 'country': 'DE'
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_update_plant(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        plant = PlantCode.objects.create(tenant=tenant, code='P1', name='Plant One', country='DE')
        api_client.force_authenticate(user=viewer)

        response = api_client.patch(f'/api/tenants/{tenant.slug}/plants/{plant.id}/', {'name': 'Updated Plant'})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_delete_plant(self, api_client, setup_users):
        tenant, admin, viewer = setup_users
        plant = PlantCode.objects.create(tenant=tenant, code='P1', name='Plant One', country='DE')
        api_client.force_authenticate(user=viewer)

        response = api_client.delete(f'/api/tenants/{tenant.slug}/plants/{plant.id}/')
        assert response.status_code == status.HTTP_403_FORBIDDEN
