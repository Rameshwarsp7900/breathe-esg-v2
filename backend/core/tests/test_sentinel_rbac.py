import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, IngestionBatch, EmissionRecord, PlantCode
import io

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")

    admin_user = User.objects.create_user(username="admin_user", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    viewer_user = User.objects.create_user(username="viewer_user", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US")

    return tenant, admin_user, viewer_user, record, plant

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/approve/'
    response = api_client.post(url)

    # Currently it might return 200 because of the bug
    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.status == 'pending_review'

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/edit/'
    response = api_client.patch(url, {'raw_quantity': 500})

    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.raw_quantity != 500

@pytest.mark.django_db
def test_viewer_cannot_create_plant_code(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/plants/'
    response = api_client.post(url, {'code': 'P2', 'name': 'Plant 2', 'country': 'FR'})

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert PlantCode.objects.filter(code='P2').count() == 0

@pytest.mark.django_db
def test_viewer_cannot_delete_plant_code(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/plants/{plant.id}/'
    response = api_client.delete(url)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert PlantCode.objects.filter(id=plant.id).exists()

@pytest.mark.django_db
def test_viewer_cannot_lock_record(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    # Approve first as admin so it's lockable
    record.status = 'approved'
    record.save()

    url = f'/api/tenants/{tenant.slug}/records/{record.id}/lock/'
    response = api_client.post(url)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    record.refresh_from_db()
    assert record.status == 'approved'

@pytest.mark.django_db
def test_viewer_cannot_ingest_file(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/ingest/sap_fuel/'
    csv_content = "Werk;Materialbezeichnung;Materialgruppe;Periode;Menge;Mengeneinheit;Betrag;Waehrung;Kostenstelle;Bewegungsart\n1000;Diesel;B001;2024001;1000;L;700;EUR;CC01;201"
    file = io.BytesIO(csv_content.encode('utf-8'))
    file.name = 'test.csv'

    response = api_client.post(url, {'file': file}, format='multipart')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_use_chatbot(api_client, setup_data):
    tenant, admin_user, viewer_user, record, plant = setup_data
    api_client.force_authenticate(user=viewer_user)

    url = f'/api/tenants/{tenant.slug}/chat/'
    response = api_client.post(url, {'message': 'Hello'}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN
