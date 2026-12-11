from django import forms
from django.core.files.uploadedfile import UploadedFile
from django.core.validators import FileExtensionValidator
from django.db.models import Q

from pataamiga.forms import BootstrapFormMixin
from usuarios.models import UF_CHOICES

from .models import Pet

TAMANHO_MAXIMO_FOTO_MB = 3


class PetForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Pet
        fields = [
            'nome', 'especie', 'porte', 'raca', 'idade_meses',
            'vacina_em_dia', 'castrado', 'descricao', 'foto',
        ]
        widgets = {
            'idade_meses': forms.NumberInput(attrs={'min': 0, 'max': 360}),
            'descricao': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Personalidade, cuidados especiais, história...'}
            ),
            # FileInput simples: sem arquivo novo, a foto atual é mantida
            'foto': forms.FileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
        }
        help_texts = {
            'idade_meses': 'Ex.: 2 anos = 24 meses. Se não souber, coloque uma estimativa.',
            'foto': f'JPG, PNG ou WEBP de até {TAMANHO_MAXIMO_FOTO_MB} MB. Sem foto, usamos uma imagem padrão.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['foto'].validators.append(FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']))

    def clean_foto(self):
        foto = self.cleaned_data.get('foto')
        # Só confere o tamanho quando um arquivo novo foi enviado
        if isinstance(foto, UploadedFile) and foto.size > TAMANHO_MAXIMO_FOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f'A foto deve ter no máximo {TAMANHO_MAXIMO_FOTO_MB} MB.')
        return foto


class PetFiltroForm(BootstrapFormMixin, forms.Form):
    """Filtros da busca de pets. Todos são opcionais e podem ser combinados (via GET)."""

    IDADES = [
        ('', 'Qualquer idade'),
        ('filhote', 'Filhote (até 1 ano)'),
        ('adulto', 'Adulto (1 a 7 anos)'),
        ('idoso', 'Idoso (8 anos ou mais)'),
    ]
    SITUACOES = [
        ('', 'Disponíveis e em processo'),
        (Pet.Status.DISPONIVEL, 'Só disponíveis'),
        (Pet.Status.ADOTADO, 'Já adotados'),
    ]
    # A ordenação só aceita estas opções (nada do usuário vai direto pro order_by)
    ORDENS = [
        ('-criado_em', 'Mais recentes'),
        ('nome', 'Nome (A-Z)'),
        ('idade_meses', 'Mais novos'),
        ('-idade_meses', 'Mais velhos'),
    ]

    q = forms.CharField(
        label='Buscar',
        required=False,
        max_length=80,
        widget=forms.TextInput(attrs={'type': 'search', 'placeholder': 'Nome ou raça'}),
    )
    especie = forms.ChoiceField(label='Espécie', required=False, choices=[('', 'Todas')] + Pet.Especie.choices)
    porte = forms.ChoiceField(label='Porte', required=False, choices=[('', 'Todos')] + Pet.Porte.choices)
    idade = forms.ChoiceField(label='Idade', required=False, choices=IDADES)
    uf = forms.ChoiceField(label='Estado', required=False, choices=[('', 'Todos')] + UF_CHOICES)
    cidade = forms.CharField(label='Cidade', required=False, max_length=100)
    vacinado = forms.BooleanField(label='Vacinação em dia', required=False)
    castrado = forms.BooleanField(label='Castrado', required=False)
    situacao = forms.ChoiceField(label='Situação', required=False, choices=SITUACOES)
    ordem = forms.ChoiceField(label='Ordenar por', required=False, choices=ORDENS)

    def filtrar(self, pets):
        dados = self.cleaned_data

        if dados['q']:
            pets = pets.filter(Q(nome__icontains=dados['q']) | Q(raca__icontains=dados['q']))
        if dados['especie']:
            pets = pets.filter(especie=dados['especie'])
        if dados['porte']:
            pets = pets.filter(porte=dados['porte'])

        if dados['idade'] == 'filhote':
            pets = pets.filter(idade_meses__lt=12)
        elif dados['idade'] == 'adulto':
            pets = pets.filter(idade_meses__gte=12, idade_meses__lt=96)
        elif dados['idade'] == 'idoso':
            pets = pets.filter(idade_meses__gte=96)

        # A localização do pet é a da ONG responsável (3FN: não repetimos cidade no pet)
        if dados['uf']:
            pets = pets.filter(ong__uf=dados['uf'])
        if dados['cidade']:
            pets = pets.filter(ong__cidade__icontains=dados['cidade'])

        if dados['vacinado']:
            pets = pets.filter(vacina_em_dia=True)
        if dados['castrado']:
            pets = pets.filter(castrado=True)

        if dados['situacao']:
            pets = pets.filter(status=dados['situacao'])
        else:
            pets = pets.exclude(status=Pet.Status.ADOTADO)

        return pets.order_by(dados['ordem'] or '-criado_em')
