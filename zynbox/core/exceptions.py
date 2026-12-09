"""Standardized JSON exception handler for Web and Android API clients."""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    if isinstance(data, dict) and "detail" in data and len(data) == 1:
        error_payload = {
            "success": False,
            "status_code": response.status_code,
            "error": str(data["detail"]),
            "details": None,
        }
    else:
        error_payload = {
            "success": False,
            "status_code": response.status_code,
            "error": "Request validation or processing failed.",
            "details": data,
        }

    response.data = error_payload
    return response
