from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Registered in settings.py as the global exception handler.
    Wraps DRF's default handler output in our standard error format.
    """
    # Calling DRF's default handler first to get the standard response
    response = exception_handler(exc, context)

    if response is not None:
        original_data = response.data

        if isinstance(original_data, dict):
            message = original_data.get('detail', 'An error occurred.')
            errors = {k: v for k, v in original_data.items() if k != 'detail'}
        elif isinstance(original_data, list):
            message = 'Validation error.'
            errors = original_data
        else:
            message = str(original_data)
            errors = None

        response.data = {
            'success': False,
            'message': str(message),
        }
        if errors:
            response.data['errors'] = errors

    return response