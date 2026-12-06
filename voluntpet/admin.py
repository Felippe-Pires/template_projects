from django.contrib import admin

from .models import Tarefa, Voluntario

admin.site.register(Voluntario)
admin.site.register(Tarefa)