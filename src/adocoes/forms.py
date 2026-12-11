from django import forms
from django.core.exceptions import ValidationError

from pataamiga.forms import BootstrapFormMixin
from pets.models import Pet

from .models import SolicitacaoAdocao


class SolicitacaoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SolicitacaoAdocao
        fields = ['mensagem_interesse']
        widgets = {'mensagem_interesse': forms.Textarea(attrs={'rows': 6})}

    def clean(self):
        cleaned_data = super().clean()
        # adotante e pet não são campos do form, então o ModelForm não confere a
        # UniqueConstraint sozinho. Conferimos aqui para mostrar uma mensagem amigável.
        try:
            self.instance.validate_constraints()
        except ValidationError as erro:
            raise forms.ValidationError(erro.messages)
        return cleaned_data


class RespostaForm(BootstrapFormMixin, forms.Form):
    """Resposta da ONG. A ação vem do botão clicado (Aprovar ou Recusar)."""

    acao = forms.ChoiceField(choices=[('aprovar', 'Aprovar'), ('recusar', 'Recusar')])
    observacao = forms.CharField(
        label='Mensagem para o adotante (opcional)',
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Ex.: próximos passos, visita, documentos...'}),
    )


class RelatorioFiltroForm(BootstrapFormMixin, forms.Form):
    data_inicio = forms.DateField(
        label='De',
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    data_fim = forms.DateField(
        label='Até',
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    status = forms.ChoiceField(
        label='Status do pedido',
        required=False,
        choices=[('', 'Todos')] + SolicitacaoAdocao.StatusPedido.choices,
    )
    especie = forms.ChoiceField(label='Espécie', required=False, choices=[('', 'Todas')] + Pet.Especie.choices)

    def clean(self):
        cleaned_data = super().clean()
        inicio, fim = cleaned_data.get('data_inicio'), cleaned_data.get('data_fim')
        if inicio and fim and inicio > fim:
            raise forms.ValidationError('A data inicial não pode ser depois da data final.')
        return cleaned_data
