from django.contrib import admin

from .models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('nome', 'especie', 'raca', 'porte', 'idade_meses', 'status', 'ativo', 'ong', 'criado_em')
    list_filter = ('especie', 'porte', 'status', 'ativo', 'vacina_em_dia', 'castrado')
    search_fields = ('nome', 'raca', 'ong__nome', 'ong__cidade')
    list_select_related = ('ong',)
    readonly_fields = ('temperamento',)
    date_hierarchy = 'criado_em'
    actions = ['inativar_pets']

    @admin.action(description='Inativar pets selecionados (exclusão lógica)')
    def inativar_pets(self, request, queryset):
        # Usa o método do model para recusar também os pedidos pendentes
        pets = list(queryset.filter(ativo=True))
        for pet in pets:
            pet.inativar()
        self.message_user(request, f'{len(pets)} pet(s) inativado(s).')
