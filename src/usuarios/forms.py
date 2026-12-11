from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)

from pataamiga.forms import BootstrapFormMixin

from .models import Usuario


# ---------------------------------------------------------------------------
# Django Admin
# ---------------------------------------------------------------------------
class UsuarioCreationForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ('email', 'nome', 'tipo_usuario')


class UsuarioChangeForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = '__all__'


# ---------------------------------------------------------------------------
# Site
# ---------------------------------------------------------------------------
WIDGETS_CONTATO = {
    'telefone': forms.TextInput(attrs={'placeholder': '(61) 98765-4321', 'autocomplete': 'tel'}),
    'cep': forms.TextInput(attrs={'placeholder': '00000-000', 'inputmode': 'numeric', 'autocomplete': 'postal-code'}),
    'logradouro': forms.TextInput(attrs={'autocomplete': 'address-line1'}),
    'cidade': forms.TextInput(attrs={'autocomplete': 'address-level2'}),
}


class CidadeObrigatoriaParaOngMixin:
    """ONG precisa informar cidade e UF: é por elas que os pets aparecem na busca."""

    def clean(self):
        cleaned_data = super().clean()
        tipo = cleaned_data.get('tipo_usuario') or self.instance.tipo_usuario
        if tipo == Usuario.TipoUsuario.ONG_ADMIN:
            for campo in ('cidade', 'uf'):
                if not cleaned_data.get(campo):
                    self.add_error(campo, 'Obrigatório para ONGs (é usado na busca de pets).')
        return cleaned_data


class CadastroForm(BootstrapFormMixin, CidadeObrigatoriaParaOngMixin, UserCreationForm):
    tipo_usuario = forms.ChoiceField(
        label='Como você vai usar o PataAmiga?',
        choices=[
            (Usuario.TipoUsuario.ADOTANTE, 'Quero adotar um pet'),
            (Usuario.TipoUsuario.ONG_ADMIN, 'Represento uma ONG ou abrigo'),
        ],
        initial=Usuario.TipoUsuario.ADOTANTE,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Usuario
        fields = ('tipo_usuario', 'nome', 'email', 'telefone', 'cep', 'logradouro', 'bairro', 'cidade', 'uf')
        widgets = {
            **WIDGETS_CONTATO,
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
        }


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'E-mail'
        self.fields['username'].widget.input_type = 'email'
        self.fields['username'].widget.attrs['autocomplete'] = 'email'


class PerfilForm(BootstrapFormMixin, CidadeObrigatoriaParaOngMixin, forms.ModelForm):
    # E-mail e tipo de conta não mudam por aqui (o e-mail é o login)
    class Meta:
        model = Usuario
        fields = ('nome', 'telefone', 'cep', 'logradouro', 'bairro', 'cidade', 'uf')
        widgets = WIDGETS_CONTATO


class AlterarSenhaForm(BootstrapFormMixin, PasswordChangeForm):
    pass
