import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode
import io

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_rbac_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    admin_user = User.objects.create_user(username="admin", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    analyst_user = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=analyst_user, tenant=tenant, role="analyst")

    viewer_user = User.objects.create_user(username="viewer", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code='P1000', name='Test Plant', country='DE')

    return tenant, admin_user, analyst_user, viewer_user, record, plant

@pytest.mark.django_db
class TestRBAC:
    def test_viewer_cannot_approve_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)
        assert response.status_code == 403
        assert "cannot perform this action" in response.data['error']

    def test_viewer_cannot_flag_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/flag/'
        response = api_client.post(url, {'codes': ['outlier_value']})
        assert response.status_code == 403

    def test_viewer_cannot_reject_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/reject/'
        response = api_client.post(url)
        assert response.status_code == 403

    def test_viewer_cannot_edit_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
        response = api_client.patch(url, {'raw_quantity': 200.0})
        assert response.status_code == 403

    def test_viewer_cannot_lock_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        record.status = 'approved'
        record.save()
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/lock/'
        response = api_client.post(url)
        assert response.status_code == 403

    def test_viewer_cannot_ingest_data(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/ingest/sap_fuel/'
        csv_content = "Werk;Materialbezeichnung;Materialgruppe;Periode;Menge;Mengeneinheit;Betrag;Waehrung;Kostenstelle;Bewegungsart\n1000;Diesel;B001;2024001;1000;L;700;EUR;CC01;201"
        file = io.BytesIO(csv_content.encode('utf-8'))
        file.name = 'test.csv'
        response = api_client.post(url, {'file': file}, format='multipart')
        assert response.status_code == 403

    def test_viewer_cannot_create_plant(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/plants/'
        response = api_client.post(url, {'code': 'P2000', 'name': 'New Plant', 'country': 'US'})
        assert response.status_code == 403

    def test_viewer_cannot_delete_plant(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=viewer_user)
        url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
        response = api_client.delete(url)
        assert response.status_code == 403

    def test_analyst_can_approve_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=analyst_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)
        assert response.status_code == 200
        record.refresh_from_db()
        assert record.status == 'approved'

    def test_admin_can_approve_record(self, api_client, setup_rbac_data):
        tenant, admin_user, analyst_user, viewer_user, record, plant = setup_rbac_data
        api_client.force_authenticate(user=admin_user)
        url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
        response = api_client.post(url)
        assert response.status_code == 200
        record.refresh_from_db()
        assert record.status == 'approved'
