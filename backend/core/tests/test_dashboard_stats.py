import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, PlantCode, EmissionRecord, IngestionBatch

@pytest.mark.django_db
def test_dashboard_stats_optimized():
    client = APIClient()
    tenant = Tenant.objects.create(name="Test Tenant", slug="test-tenant")
    user = User.objects.create_user(username="testuser", password="password")
    TenantMembership.objects.create(user=user, tenant=tenant, role='admin')

    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel', status='success')
    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='1', status='approved', co2e_kg=100.0,
        activity_date='2023-01-01', country='US'
    )
    EmissionRecord.objects.create(
        tenant=tenant, batch=batch, scope='2', status='pending_review', co2e_kg=50.0,
        activity_date='2023-01-02', country='IN'
    )

    PlantCode.objects.create(tenant=tenant, code='P1', name='Plant 1', country='US', region='Region 1')

    client.force_authenticate(user=user)
    # The URL pattern for dashboard doesn't have a name in urls.py, using direct path
    url = f'/api/tenants/test-tenant/dashboard/'
    response = client.get(url)

    assert response.status_code == 200
    data = response.data
    assert data['total_records'] == 2
    assert data['approved'] == 1
    assert data['pending_review'] == 1
    assert float(data['total_co2e_kg']) == 150.0
    assert 'US' in data['available_countries']
    assert 'IN' in data['available_countries']
    assert 'Region 1' in data['available_regions']
    assert len(data['available_plants']) == 1
    assert data['available_plants'][0]['code'] == 'P1'
