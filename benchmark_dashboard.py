import os
import django
from django.db import connection
from django.test.utils import CaptureQueriesContext

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'breathe_esg.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Tenant, TenantMembership
from core.views import dashboard_stats
from rest_framework.test import APIRequestFactory, force_authenticate

def benchmark():
    factory = APIRequestFactory()
    user = User.objects.get(username='admin')
    tenant = Tenant.objects.get(slug='acme')

    request = factory.get(f'/api/tenants/{tenant.slug}/dashboard/')
    force_authenticate(request, user=user)

    with CaptureQueriesContext(connection) as queries:
        response = dashboard_stats(request, tenant_slug=tenant.slug)

    print(f"Total queries: {len(queries)}")
    # for q in queries:
    #    print(f"--- {q['sql']}")

if __name__ == "__main__":
    benchmark()
