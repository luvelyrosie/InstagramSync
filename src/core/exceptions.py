from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError
from rest_framework.serializers import as_serializer_error
from django.http import Http404


class ApplicationError(Exception):
    def __init__(self, message, extra=None):
        super().__init__(message)
        self.message = message
        self.extra = extra or {}


def custom_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(as_serializer_error(exc))
    
    response = exception_handler(exc, context)
    
    if response is not None:
        if isinstance(response.data, dict):
            if 'detail' in response.data and len(response.data) == 1:
                response.data = {
                    'errors': {'message': str(response.data['detail'])}
                }
            else:
                response.data = {'errors': response.data}
        else:
            response.data = {'errors': {'detail': str(response.data)}}
        return response
    
    if isinstance(exc, Http404):
        return Response(
            {'errors': {'message': 'Resource not found'}},
            status=status.HTTP_404_NOT_FOUND)
    
    if isinstance(exc, ApplicationError):
        return Response(
            {'errors': {'message': exc.message, 'extra': exc.extra}},
            status=status.HTTP_400_BAD_REQUEST)
    
    return Response(
        {'errors': {'message': 'Internal server error'}},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR)