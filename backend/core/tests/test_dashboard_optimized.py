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
def setup_dashboard_data(db):
    tenant = Tenant.objects.create(name="Test Corp", slug="test-corp")
    user = User.objects.create_user(username="analyst", password="password123")
    TenantMembership.objects.create(user=user, tenant=tenant, role="analyst")

    PlantCode.objects.create(tenant=tenant, code="1000", name="Plant 1", country="DE", region="Bavaria")
    PlantCode.objects.create(tenant=tenant, code="2000", name="Plant 2", country="US", region="California")

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel', uploaded_by=user)

    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='approved', co2e_kg=1000.0,
        country="DE", plant_code="1000"
    )
    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', category='Stationary',
        source_type='sap_fuel', status='pending_review', co2e_kg=500.0,
        country="US", plant_code="2000"
    )
    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='2', category='Electricity',
        source_type='utility_electricity', status='flagged', co2e_kg=2000.0,
        country="FR"
    )

    return tenant, user

@pytest.mark.django_db
def test_dashboard_stats_optimized(api_client, setup_dashboard_data):
    tenant, user = setup_dashboard_data
    api_client.force_authenticate(user=user)

    url = f'/api/tenants/{tenant.slug}/dashboard/'
    response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.data

    assert data['total_records'] == 3
    assert data['approved'] == 1
    assert data['pending_review'] == 1
    assert data['flagged'] == 1
    assert data['total_co2e_kg'] == 3500.0
    assert data['total_co2e_t'] == 3.5

    assert 'scope_1' in data['scope_breakdown']
    assert 'scope_2' in data['scope_breakdown']
    assert data['scope_breakdown']['scope_1'] == 1.5
    assert data['scope_breakdown']['scope_2'] == 2.0

    assert 'sap_fuel' in data['source_breakdown']
    assert 'utility_electricity' in data['source_breakdown']

    assert set(data['available_countries']) == {'DE', 'US', 'FR'}
    assert set(data['available_regions']) == {'Bavaria', 'California'}
    assert len(data['available_plants']) == 2
    assert {p['code'] for p in data['available_plants']} == {'1000', '2000'}

    assert len(data['recent_batches']) == 1
    assert data['recent_batches'][0]['uploaded_by_name'] == 'analyst'
