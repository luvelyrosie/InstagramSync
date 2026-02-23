from rest_framework import status
from rest_framework.response import Response


def error_response(message, code=status.HTTP_400_BAD_REQUEST, extra=None):
    return Response(
        {'errors': {'message': message, 'extra': extra or {}}},
        status=code)


def not_found_error(resource='Resource'):
    return error_response(
        f'{resource} not found',
        status.HTTP_404_NOT_FOUND)


def validation_error(errors):
    return Response(
        {'errors': errors},
        status=status.HTTP_400_BAD_REQUEST)