from django import forms

from .models import RegistroSaude


class RegistroSaudeForm(forms.ModelForm):
    class Meta:
        model = RegistroSaude
        fields = ["animal", "tipo", "descricao", "data", "data_retorno", "observacoes"]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "data_retorno": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "observacoes": forms.Textarea(attrs={"rows": 3}),
        }

    def _init_(self, *args, animais=None, **kwargs):
        super()._init_(*args, **kwargs)
        if animais is not None:
            self.fields["animal"].queryset = animais

    def clean(self):
        dados = super().clean()
        data = dados.get("data")
        retorno = dados.get("data_retorno")
        if data and retorno and retorno < data:
            self.add_error("data_retorno", "O retorno não pode ser antes da data do registro.")
        return dados