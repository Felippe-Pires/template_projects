from django import forms

from .models import Doador, Movimentacao, Produto


class DoadorForm(forms.ModelForm):
    class Meta:
        model = Doador
        fields = ["organizacao", "nome", "telefone", "email"]


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ["organizacao", "nome", "unidade", "estoque_minimo"]
        labels = {"estoque_minimo": "Estoque mínimo"}


class MovimentacaoForm(forms.ModelForm):
    class Meta:
        model = Movimentacao
        fields = ["produto", "tipo", "quantidade", "data", "doador", "observacao"]
        labels = {"doador": "Doador (opcional)", "observacao": "Observação"}
        widgets = {"data": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}