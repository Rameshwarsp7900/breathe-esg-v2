import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership, IngestionBatch
from django.test.utils import CaptureQueriesContext
from django.db import connection

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def setup_performance_data(db):
    tenant = Tenant.objects.create(name="Perf Corp", slug="perf-corp")
    user = User.objects.create_user(username="perf_user", password="password123")
    TenantMembership.objects.create(user=user, tenant=tenant, role="admin")

    # Create 10 batches
    for i in range(10):
        IngestionBatch.objects.create(
            tenant=tenant,
            source_type='sap_fuel',
            uploaded_by=user,
            total_rows=100,
            success_rows=100
        )
    return tenant, user

@pytest.mark.django_db
def test_dashboard_stats_n_plus_one(api_client, setup_performance_data):
    tenant, user = setup_performance_data
    api_client.force_authenticate(user=user)

    url = f"/api/tenants/{tenant.slug}/dashboard/"

    with CaptureQueriesContext(connection) as queries:
        response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK

    # Let's count how many queries we have.
    # Without select_related('uploaded_by'), we expect many queries to auth_user table.
    query_count = len(queries)
    print(f"\nTotal queries for dashboard_stats: {query_count}")

    # For 5 recent batches (as limited in view), if N+1 exists,
    # we'd see 5 extra queries for the user names.
    # We want to reduce this.

@pytest.mark.django_db
def test_batch_list_n_plus_one(api_client, setup_performance_data):
    tenant, user = setup_performance_data
    api_client.force_authenticate(user=user)

    # IngestionBatchViewSet
    url = f"/api/tenants/{tenant.slug}/batches/"

    with CaptureQueriesContext(connection) as queries:
        response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    query_count = len(queries)
    print(f"\nTotal queries for batch list: {query_count}")
