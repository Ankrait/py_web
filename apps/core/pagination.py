"""Кастомная пагинация"""
from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Стандартная пагинация"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class SmallResultsSetPagination(PageNumberPagination):
    """Маленькая пагинация для списков"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50