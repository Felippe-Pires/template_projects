from django.contrib import admin

from .models import Doador, Movimentacao, Produto

admin.site.register(Doador)
admin.site.register(Produto)
admin.site.register(Movimentacao)