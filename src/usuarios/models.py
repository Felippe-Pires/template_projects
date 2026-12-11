from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator
from django.db import models

UF_CHOICES = [
    ('AC', 'Acre'), ('AL', 'Alagoas'), ('AP', 'Amapá'), ('AM', 'Amazonas'),
    ('BA', 'Bahia'), ('CE', 'Ceará'), ('DF', 'Distrito Federal'),
    ('ES', 'Espírito Santo'), ('GO', 'Goiás'), ('MA', 'Maranhão'),
    ('MT', 'Mato Grosso'), ('MS', 'Mato Grosso do Sul'), ('MG', 'Minas Gerais'),
    ('PA', 'Pará'), ('PB', 'Paraíba'), ('PR', 'Paraná'), ('PE', 'Pernambuco'),
    ('PI', 'Piauí'), ('RJ', 'Rio de Janeiro'), ('RN', 'Rio Grande do Norte'),
    ('RS', 'Rio Grande do Sul'), ('RO', 'Rondônia'), ('RR', 'Roraima'),
    ('SC', 'Santa Catarina'), ('SP', 'São Paulo'), ('SE', 'Sergipe'),
    ('TO', 'Tocantins'),
]

cep_validator = RegexValidator(r'^\d{5}-?\d{3}$', 'Informe um CEP válido (ex.: 70040-010).')
telefone_validator = RegexValidator(
    r'^\(?\d{2}\)?\s?9?\d{4}-?\d{4}$',
    'Informe um telefone com DDD (ex.: (61) 98765-4321).',
)


class UsuarioManager(BaseUserManager):
    """Manager para login por e-mail (o padrão do Django usa username)."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('O e-mail é obrigatório.')
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('tipo_usuario', self.model.TipoUsuario.ONG_ADMIN)

        if extra_fields.get('is_staff') is not True or extra_fields.get('is_superuser') is not True:
            raise ValueError('Superusuário precisa ter is_staff=True e is_superuser=True.')
        return self._create_user(email, password, **extra_fields)

    def get_by_natural_key(self, email):
        # Usado no login: "Ana@Example.com" encontra "ana@example.com"
        return self.get(email=email.lower())


class Usuario(AbstractUser):
    """
    Usuário da plataforma. Um único model para os dois perfis (RBAC simples):
    - ADOTANTE: busca pets e envia solicitações de adoção;
    - ONG_ADMIN: cadastra pets e analisa as solicitações recebidas.
    """

    class TipoUsuario(models.TextChoices):
        ADOTANTE = 'ADOTANTE', 'Adotante'
        ONG_ADMIN = 'ONG_ADMIN', 'ONG / Administrador'

    # Login por e-mail: removemos os campos do AbstractUser que não usamos
    username = None
    first_name = None
    last_name = None

    nome = models.CharField('nome completo ou nome da ONG', max_length=150)
    email = models.EmailField('e-mail', unique=True)
    telefone = models.CharField(max_length=20, blank=True, validators=[telefone_validator])
    tipo_usuario = models.CharField(
        'tipo de usuário',
        max_length=10,
        choices=TipoUsuario.choices,
        default=TipoUsuario.ADOTANTE,
    )

    # Endereço (preenchido com ajuda do ViaCEP na Etapa 3, mas pode ser digitado à mão)
    cep = models.CharField('CEP', max_length=9, blank=True, validators=[cep_validator])
    logradouro = models.CharField(max_length=150, blank=True)
    bairro = models.CharField(max_length=100, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    uf = models.CharField('UF', max_length=2, choices=UF_CHOICES, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nome']

    objects = UsuarioManager()

    class Meta:
        verbose_name = 'usuário'
        verbose_name_plural = 'usuários'
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} <{self.email}>'

    def clean(self):
        super().clean()
        self.email = self.email.lower()
        # Guarda sempre no formato 00000-000
        digitos = ''.join(c for c in self.cep if c.isdigit())
        if len(digitos) == 8:
            self.cep = f'{digitos[:5]}-{digitos[5:]}'

    def get_full_name(self):
        return self.nome

    def get_short_name(self):
        return self.nome.split(' ')[0] if self.nome else self.email

    @property
    def is_ong(self):
        return self.tipo_usuario == self.TipoUsuario.ONG_ADMIN

    @property
    def is_adotante(self):
        return self.tipo_usuario == self.TipoUsuario.ADOTANTE

    @property
    def localizacao(self):
        if self.cidade and self.uf:
            return f'{self.cidade}/{self.uf}'
        return self.cidade or self.uf or 'Não informada'
