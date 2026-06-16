import os
import django
import uuid

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'breathe_esg.settings')
django.setup()

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, EmissionRecord, PlantCode, IngestionBatch
from django.test import RequestFactory
from core.views import dashboard_stats
from rest_framework.test import force_authenticate

def benchmark():
    # Setup data
    tenant_slug = f"test-{uuid.uuid4().hex[:6]}"
    tenant = Tenant.objects.create(name="Test Tenant", slug=tenant_slug)
    user = User.objects.create(username=f"user-{uuid.uuid4().hex[:6]}")
    TenantMembership.objects.create(user=user, tenant=tenant, role="admin")

    # Create some records to ensure queries are exercised
    batch = IngestionBatch.objects.create(tenant=tenant, source_type='sap_fuel', uploaded_by=user)
    EmissionRecord.objects.create(tenant=tenant, batch=batch, scope='1', status='pending_review', co2e_kg=100, country='US', activity_date='2024-01-01')
    PlantCode.objects.create(tenant=tenant, code='P1', name='Plant 1', country='US', region='East')

    factory = RequestFactory()
    request = factory.get(f'/api/tenants/{tenant.slug}/dashboard/')
    force_authenticate(request, user=user)
    request.user = user

    # Ensure everything is loaded
    connection.ensure_connection()

    print("Starting capture...")
    with CaptureQueriesContext(connection) as queries:
        response = dashboard_stats(request, tenant.slug)
        print(f"Response status: {response.status_code}")
        if response.status_code != 200:
            print(f"Response data: {response.data}")
        print(f"Total queries: {len(queries)}")
        for i, q in enumerate(queries, 1):
            print(f"{i}. {q['sql'][:100]}...")

if __name__ == "__main__":
    benchmark()
