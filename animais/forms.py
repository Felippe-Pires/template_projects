from django import forms

from .models import Animal


class AnimalForm(forms.ModelForm):
    class Meta:
        model = Animal
        fields = ["organizacao", "nome", "especie", "raca", "idade_meses", "situacao"]