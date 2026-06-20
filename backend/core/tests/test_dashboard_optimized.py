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
    user = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=user, tenant=tenant, role="analyst")
    PlantCode.objects.create(tenant=tenant, code="P1", name="Plant 1", country="US", region="IL")
    return tenant, user

@pytest.mark.django_db
def test_dashboard_stats_logic(api_client, setup_data):
    tenant, user = setup_data
    api_client.force_authenticate(user=user)

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel')
    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='approved', co2e_kg=1000.0,
        activity_date='2024-01-01', country='US'
    )
    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=500.0,
        activity_date='2024-01-02', country='US'
    )

    url = f'/api/tenants/{tenant.slug}/dashboard/'
    response = api_client.get(url)

    assert response.status_code == 200
    data = response.data
    assert data['total_records'] == 2
    assert data['approved'] == 1
    assert data['pending_review'] == 1
    assert data['total_co2e_kg'] == 1500.0
    assert data['total_co2e_t'] == 1.5
    assert 'P1' in [p['code'] for p in data['available_plants']]
    assert 'US' in data['available_countries']
    assert 'IL' in data['available_regions']
