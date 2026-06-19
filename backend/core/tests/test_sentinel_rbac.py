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
def setup_data(db):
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
    plant = PlantCode.objects.create(tenant=tenant, code="P100", name="Plant 1", country="US")

    return tenant, viewer, analyst, record, plant

@pytest.mark.django_db
class TestEmissionRecordRBAC:
    def test_viewer_cannot_approve(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('records-approve', kwargs={'tenant_slug': tenant.slug, 'pk': record.id})
        response = api_client.post(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_analyst_can_approve(self, api_client, setup_data):
        tenant, _, analyst, record, _ = setup_data
        api_client.force_authenticate(user=analyst)
        url = reverse('records-approve', kwargs={'tenant_slug': tenant.slug, 'pk': record.id})
        response = api_client.post(url)
        assert response.status_code == status.HTTP_200_OK

    def test_viewer_cannot_flag(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('records-flag', kwargs={'tenant_slug': tenant.slug, 'pk': record.id})
        response = api_client.post(url, {'codes': ['manual_review']})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_reject(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('records-reject', kwargs={'tenant_slug': tenant.slug, 'pk': record.id})
        response = api_client.post(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_lock(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        record.status = 'approved'
        record.save()
        api_client.force_authenticate(user=viewer)
        url = reverse('records-lock', kwargs={'tenant_slug': tenant.slug, 'pk': record.id})
        response = api_client.post(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_edit(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('records-edit', kwargs={'tenant_slug': tenant.slug, 'pk': record.id})
        response = api_client.patch(url, {'raw_quantity': 200})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_bulk_approve(self, api_client, setup_data):
        tenant, viewer, _, record, _ = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('records-bulk-approve', kwargs={'tenant_slug': tenant.slug})
        response = api_client.post(url, {'ids': [str(record.id)]})
        assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
class TestPlantCodeRBAC:
    def test_viewer_cannot_create_plant(self, api_client, setup_data):
        tenant, viewer, _, _, _ = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('plants-list', kwargs={'tenant_slug': tenant.slug})
        response = api_client.post(url, {'code': 'P200', 'name': 'Plant 2', 'country': 'DE'})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_update_plant(self, api_client, setup_data):
        tenant, viewer, _, _, plant = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('plants-detail', kwargs={'tenant_slug': tenant.slug, 'pk': plant.id})
        response = api_client.patch(url, {'name': 'Updated Name'})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_cannot_delete_plant(self, api_client, setup_data):
        tenant, viewer, _, _, plant = setup_data
        api_client.force_authenticate(user=viewer)
        url = reverse('plants-detail', kwargs={'tenant_slug': tenant.slug, 'pk': plant.id})
        response = api_client.delete(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_analyst_can_create_plant(self, api_client, setup_data):
        tenant, _, analyst, _, _ = setup_data
        api_client.force_authenticate(user=analyst)
        url = reverse('plants-list', kwargs={'tenant_slug': tenant.slug})
        response = api_client.post(url, {'code': 'P200', 'name': 'Plant 2', 'country': 'DE'})
        assert response.status_code == status.HTTP_201_CREATED
