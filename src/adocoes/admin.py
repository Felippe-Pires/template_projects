from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import SolicitacaoAdocao


@admin.register(SolicitacaoAdocao)
class SolicitacaoAdocaoAdmin(admin.ModelAdmin):
    list_display = ('pet', 'adotante', 'status_pedido', 'data_solicitacao', 'atualizado_em')
    list_filter = ('status_pedido', 'pet__especie')
    search_fields = ('pet__nome', 'adotante__nome', 'adotante__email')
    list_select_related = ('pet', 'adotante')
    readonly_fields = ('data_solicitacao', 'atualizado_em')
    actions = ['aprovar_selecionadas', 'recusar_selecionadas']

    # As ações chamam os métodos do model, então valem as mesmas regras do site
    @admin.action(description='Aprovar solicitações selecionadas')
    def aprovar_selecionadas(self, request, queryset):
        for solicitacao in queryset:
            try:
                recusadas = solicitacao.aprovar()
                self.message_user(
                    request,
                    f'{solicitacao.pet.nome} adotado(a) por {solicitacao.adotante.nome}. '
                    f'{recusadas} pedido(s) concorrente(s) recusado(s).',
                )
            except ValidationError as erro:
                self.message_user(request, f'{solicitacao}: {erro.messages[0]}', level=messages.WARNING)

    @admin.action(description='Recusar solicitações selecionadas')
    def recusar_selecionadas(self, request, queryset):
        for solicitacao in queryset:
            try:
                solicitacao.recusar()
            except ValidationError as erro:
                self.message_user(request, f'{solicitacao}: {erro.messages[0]}', level=messages.WARNING)
