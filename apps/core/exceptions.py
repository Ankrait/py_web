"""Кастомные исключения"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Кастомный обработчик исключений для DRF
    """
    # Вызываем стандартный обработчик DRF
    response = exception_handler(exc, context)

    # Логируем ошибку
    logger.error(
        f'Ошибка в {context["request"].method} {context["request"].path}: '
        f'{str(exc)}',
        exc_info=True
    )

    # Добавляем кастомные сообщения
    if response is not None:
        custom_response_data = {
            'error': True,
            'status_code': response.status_code,
            'message': response.data.get('detail', str(exc)),
        }

        # Добавляем детали валидации если есть
        if isinstance(response.data, dict):
            for key, value in response.data.items():
                if key != 'detail':
                    custom_response_data[key] = value

        response.data = custom_response_data

    return response