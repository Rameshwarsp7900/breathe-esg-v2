import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    """
    Standardizes error responses and protects against Information Disclosure.
    """
    # Handle the application's internal PermissionError (from _get_tenant_membership)
    if isinstance(exc, PermissionError):
        return Response({'error': str(exc)}, status=status.HTTP_403_FORBIDDEN)

    response = exception_handler(exc, context)

    if response is None:
        logger.exception("Unhandled exception in %s", context.get('view'))
        # Protect against Information Disclosure: mask details unless in DEBUG mode
        detail = str(exc) if settings.DEBUG else "Internal server error occurred."
        return Response({'error': 'Internal server error', 'detail': detail}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    if isinstance(response.data, dict) and 'detail' in response.data:
        response.data['error'] = str(response.data.pop('detail'))

    return response
