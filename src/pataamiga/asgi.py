"""Ponto de entrada ASGI (não usamos no deploy, mas o Django gera por padrão)."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pataamiga.settings')

application = get_asgi_application()
