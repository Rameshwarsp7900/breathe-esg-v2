import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    if isinstance(exc, PermissionError):
        return Response({'error': str(exc)}, status=403)

    response = exception_handler(exc, context)
    if response is None:
        from django.conf import settings
        logger.exception("Unhandled exception in %s", context.get('view'))
        detail = str(exc) if settings.DEBUG else "An unexpected error occurred on the server."
        return Response({'error': 'Internal server error', 'detail': detail}, status=500)

    if isinstance(response.data, dict) and 'detail' in response.data:
        response.data['error'] = str(response.data.pop('detail'))
    return response
