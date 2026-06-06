import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, EmissionRecord, IngestionBatch, PlantCode

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_security_data(db):
    tenant = Tenant.objects.create(name="Secure Corp", slug="secure-corp")
    admin_user = User.objects.create_user(username="admin_user", password="password123")
    analyst_user = User.objects.create_user(username="analyst_user", password="password123")
    viewer_user = User.objects.create_user(username="viewer_user", password="password123")

    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")
    TenantMembership.objects.create(user=analyst_user, tenant=tenant, role="analyst")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P001", name="Plant 1", country="US")

    return tenant, admin_user, analyst_user, viewer_user, record, plant

@pytest.mark.django_db
class TestRBAC:
    def test_viewer_cannot_approve_record(self, api_client, setup_security_data):
        tenant, _, _, viewer, record, _ = setup_security_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        # Currently it might return 200 because RBAC is missing
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_create_plant(self, api_client, setup_security_data):
        tenant, _, _, viewer, _, _ = setup_security_data
        api_client.force_authenticate(user=viewer)

        url = f'/api/tenants/{tenant.slug}/plants/'
        response = api_client.post(url, {'code': 'P002', 'name': 'Plant 2', 'country': 'US'})

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_analyst_can_approve_record(self, api_client, setup_security_data):
        tenant, _, analyst, _, record, _ = setup_security_data
        api_client.force_authenticate(user=analyst)

        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)

        assert response.status_code == status.HTTP_200_OK

@pytest.mark.django_db
def test_information_disclosure_on_unhandled_exception(api_client, setup_security_data, settings):
    settings.DEBUG = False
    tenant, admin_user, _, _, _, _ = setup_security_data
    api_client.force_authenticate(user=admin_user)

    # Trigger an error by passing invalid data to an action that doesn't handle it well
    # or just mocking a crash if needed.
    # Let's try bulk_approve with something that causes a crash.
    url = f'/api/tenants/{tenant.slug}/records/bulk_approve/'
    # Passing None to something expecting a list might cause a crash if not handled
    response = api_client.post(url, {'ids': None}, format='json')

    if response.status_code == 500:
        # Check that the detail doesn't contain the specific exception message if it's masked
        assert 'detail' not in response.data or response.data['detail'] == 'Internal server error'
