"""Настройка Celery - удалены для упрощения проекта"""
# Note: Redis и Celery были удалены из проекта для упрощения
# Если понадобится фоновые задачи, можно использовать Django Background Tasks или библиотеку huey
# from django.core.management.base import BaseCommand
# from django.utils import timezone

# Пример с Django Background Tasks:
# from django.core.management.base import BaseCommand
# from django.core.mail import send_mail
# from django.conf import settings

# class SendEmailCommand(BaseCommand):
#     def handle(self, *args, **options):
#         send_mail(
#             'Subject here',
#             'Here is the message.',
#             'from@example.com',
#             ['to@example.com'],
#             fail_silently=False,
#         )