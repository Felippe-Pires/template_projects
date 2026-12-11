from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import UsuarioChangeForm, UsuarioCreationForm
from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    form = UsuarioChangeForm
    add_form = UsuarioCreationForm

    list_display = ('nome', 'email', 'tipo_usuario', 'cidade', 'uf', 'is_active', 'is_staff')
    list_filter = ('tipo_usuario', 'uf', 'is_active', 'is_staff')
    search_fields = ('nome', 'email', 'cidade')
    ordering = ('nome',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Dados pessoais', {'fields': ('nome', 'telefone', 'tipo_usuario')}),
        ('Endereço', {'fields': ('cep', 'logradouro', 'bairro', 'cidade', 'uf')}),
        ('Permissões', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Datas', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nome', 'tipo_usuario', 'password1', 'password2'),
        }),
    )
