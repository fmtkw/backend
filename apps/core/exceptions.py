from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class ApplicationError(Exception):
    """Domain/application error raised from services."""

    def __init__(self, message: str, *, code: str = "application_error", status_code: int = 400):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class ServiceAPIException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "application_error"
    default_detail = "Application error."

    def __init__(self, detail=None, code=None, status_code=None):
        if status_code is not None:
            self.status_code = status_code
        super().__init__(detail=detail, code=code)


def api_exception_handler(exc, context):
    if isinstance(exc, ApplicationError):
        exc = ServiceAPIException(
            detail=exc.message,
            code=exc.code,
            status_code=exc.status_code,
        )

    response = exception_handler(exc, context)
    if response is None:
        return response

    detail = response.data
    if isinstance(detail, dict) and "detail" in detail and len(detail) == 1:
        message = detail["detail"]
        code = getattr(exc, "default_code", "error")
        if hasattr(exc, "get_codes"):
            codes = exc.get_codes()
            if isinstance(codes, str):
                code = codes
        response.data = {
            "code": code,
            "message": str(message),
            "details": {},
        }
    elif isinstance(detail, dict):
        response.data = {
            "code": "validation_error",
            "message": "Invalid input.",
            "details": detail,
        }
    else:
        response.data = {
            "code": "error",
            "message": str(detail),
            "details": {},
        }
    return response
