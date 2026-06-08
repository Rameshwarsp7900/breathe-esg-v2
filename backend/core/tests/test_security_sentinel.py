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
def security_setup(db):
    tenant = Tenant.objects.create(name="Secure Corp", slug="secure-corp")

    admin_user = User.objects.create_user(username="admin_user", password="password123")
    TenantMembership.objects.create(user=admin_user, tenant=tenant, role="admin")

    analyst_user = User.objects.create_user(username="analyst_user", password="password123")
    TenantMembership.objects.create(user=analyst_user, tenant=tenant, role="analyst")

    viewer_user = User.objects.create_user(username="viewer_user", password="password123")
    TenantMembership.objects.create(user=viewer_user, tenant=tenant, role="viewer")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    record = EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=100.0
    )

    plant = PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US")

    return {
        'tenant': tenant,
        'admin': admin_user,
        'analyst': analyst_user,
        'viewer': viewer_user,
        'record': record,
        'plant': plant,
        'batch': batch
    }

@pytest.mark.django_db
def test_viewer_cannot_approve_record(api_client, security_setup):
    s = security_setup
    api_client.force_authenticate(user=s['viewer'])

    url = f"/api/tenants/{s['tenant'].slug}/records/{s['record'].id}/approve/"
    response = api_client.post(url)

    # Currently this might return 200 or 400 because viewer is not checked in the view action
    # We WANT it to be 403
    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_bulk_approve(api_client, security_setup):
    s = security_setup
    api_client.force_authenticate(user=s['viewer'])

    url = f"/api/tenants/{s['tenant'].slug}/records/bulk_approve/"
    response = api_client.post(url, {'ids': [str(s['record'].id)]}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_edit_record(api_client, security_setup):
    s = security_setup
    api_client.force_authenticate(user=s['viewer'])

    url = f"/api/tenants/{s['tenant'].slug}/records/{s['record'].id}/edit/"
    response = api_client.patch(url, {'raw_quantity': 500}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_create_plant(api_client, security_setup):
    s = security_setup
    api_client.force_authenticate(user=s['viewer'])

    url = f"/api/tenants/{s['tenant'].slug}/plants/"
    response = api_client.post(url, {'code': 'P2', 'name': 'Plant 2', 'country': 'DE'}, format='json')

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_viewer_cannot_delete_plant(api_client, security_setup):
    s = security_setup
    api_client.force_authenticate(user=s['viewer'])

    url = f"/api/tenants/{s['tenant'].slug}/plants/{s['plant'].id}/"
    response = api_client.delete(url)

    assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
def test_analyst_can_approve_record(api_client, security_setup):
    s = security_setup
    api_client.force_authenticate(user=s['analyst'])

    url = f"/api/tenants/{s['tenant'].slug}/records/{s['record'].id}/approve/"
    response = api_client.post(url)

    assert response.status_code == status.HTTP_200_OK
