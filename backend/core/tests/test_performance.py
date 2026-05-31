import pytest
from django.contrib.auth.models import User
from django.test.utils import CaptureQueriesContext
from django.db import connection
from core.models import Tenant, IngestionBatch
from core.serializers import IngestionBatchSerializer

@pytest.mark.django_db
def test_ingestion_batch_serializer_n_plus_one():
    tenant = Tenant.objects.create(name="Test Tenant", slug="test")
    user = User.objects.create(username="testuser")

    # Create 10 batches
    for i in range(10):
        IngestionBatch.objects.create(
            tenant=tenant,
            source_type='sap_fuel',
            uploaded_by=user,
            source_filename=f"file_{i}.csv"
        )

    batches = IngestionBatch.objects.filter(tenant=tenant)

    with CaptureQueriesContext(connection) as queries:
        data = IngestionBatchSerializer(batches, many=True).data

    # If not optimized, we expect 1 query for batches + 10 queries for users = 11 queries
    # If optimized with select_related, we expect 1 query total.
    print(f"\nNumber of queries without select_related: {len(queries)}")
    assert len(queries) > 1

@pytest.mark.django_db
def test_ingestion_batch_serializer_optimized():
    tenant = Tenant.objects.create(name="Test Tenant", slug="test")
    user = User.objects.create(username="testuser")

    for i in range(10):
        IngestionBatch.objects.create(
            tenant=tenant,
            source_type='sap_fuel',
            uploaded_by=user,
            source_filename=f"file_{i}.csv"
        )

    # Use select_related
    batches = IngestionBatch.objects.filter(tenant=tenant).select_related('uploaded_by')

    with CaptureQueriesContext(connection) as queries:
        data = IngestionBatchSerializer(batches, many=True).data

    print(f"\nNumber of queries with select_related: {len(queries)}")
    assert len(queries) == 1
