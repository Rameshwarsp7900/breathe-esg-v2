import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.contrib.auth.models import User
from core.models import Tenant, IngestionBatch, TenantMembership
from core.serializers import IngestionBatchSerializer

@pytest.mark.django_db
def test_ingestion_batch_serializer_n_plus_one():
    tenant = Tenant.objects.create(name="Test Tenant", slug="test")
    user = User.objects.create_user(username="testuser")

    # Create 10 batches
    for i in range(10):
        IngestionBatch.objects.create(
            tenant=tenant,
            source_type='sap_fuel',
            uploaded_by=user
        )

    # Without select_related
    batches = IngestionBatch.objects.all()

    with CaptureQueriesContext(connection) as ctx:
        serializer = IngestionBatchSerializer(batches, many=True)
        data = serializer.data

    query_count = len(ctx.captured_queries)
    print(f"\nQuery count without select_related: {query_count}")

    # One query for all batches + one query for each user in the SerializerMethodField
    # Actually it might be 1 + 10 = 11 queries.

    # Now with select_related
    batches_optimized = IngestionBatch.objects.select_related('uploaded_by').all()

    with CaptureQueriesContext(connection) as ctx_optimized:
        serializer_optimized = IngestionBatchSerializer(batches_optimized, many=True)
        data_optimized = serializer_optimized.data

    query_count_optimized = len(ctx_optimized.captured_queries)
    print(f"Query count with select_related: {query_count_optimized}")

    assert query_count > query_count_optimized
    assert query_count_optimized == 1
