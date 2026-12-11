from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models, transaction
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone

MSG_PET_INDISPONIVEL = 'Este pet não está mais disponível para adoção.'


class Pet(models.Model):

    class Especie(models.TextChoices):
        CAO = 'CAO', 'Cão'
        GATO = 'GATO', 'Gato'
        OUTRO = 'OUTRO', 'Outro'

    class Porte(models.TextChoices):
        PEQUENO = 'PEQUENO', 'Pequeno'
        MEDIO = 'MEDIO', 'Médio'
        GRANDE = 'GRANDE', 'Grande'

    class Status(models.TextChoices):
        DISPONIVEL = 'DISPONIVEL', 'Disponível'
        EM_PROCESSO = 'EM_PROCESSO', 'Em processo de adoção'
        ADOTADO = 'ADOTADO', 'Adotado'

    nome = models.CharField(max_length=80)
    especie = models.CharField('espécie', max_length=5, choices=Especie.choices)
    raca = models.CharField(
        'raça',
        max_length=80,
        default='SRD',
        help_text='Use "SRD" para animais sem raça definida (vira-lata).',
    )
    idade_meses = models.PositiveSmallIntegerField(
        'idade (em meses)',
        validators=[MaxValueValidator(360, 'Idade máxima de 360 meses (30 anos).')],
    )
    porte = models.CharField(max_length=7, choices=Porte.choices)
    vacina_em_dia = models.BooleanField('vacinação em dia', default=False)
    castrado = models.BooleanField(default=False)
    descricao = models.TextField('descrição', blank=True)
    # Preenchido automaticamente via TheDogAPI/TheCatAPI (ou etiqueta própria para SRD)
    temperamento = models.CharField(max_length=255, blank=True, editable=False)
    foto = models.ImageField(upload_to='pets/%Y/%m/', blank=True)
    status = models.CharField(max_length=11, choices=Status.choices, default=Status.DISPONIVEL)
    # Exclusão lógica: pet inativo some do site, mas o histórico de adoções continua no banco
    ativo = models.BooleanField(default=True)
    ong = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pets',
        limit_choices_to={'tipo_usuario': 'ONG_ADMIN'},
        verbose_name='ONG responsável',
    )
    criado_em = models.DateTimeField('cadastrado em', auto_now_add=True)

    class Meta:
        verbose_name = 'pet'
        verbose_name_plural = 'pets'
        ordering = ['-criado_em']

    def __str__(self):
        return f'{self.nome} ({self.get_especie_display()})'

    def get_absolute_url(self):
        return reverse('pets:detalhe', args=[self.pk])

    def clean(self):
        if self.ong_id and not self.ong.is_ong:
            raise ValidationError({'ong': 'Somente usuários do tipo ONG podem cadastrar pets.'})

    @transaction.atomic
    def inativar(self):
        """
        Exclusão lógica: o pet sai da vitrine, mas o histórico continua no banco.
        Pedidos pendentes são recusados para o adotante não ficar esperando.
        Retorna quantos pedidos foram recusados.
        """
        self.ativo = False
        if self.status == self.Status.EM_PROCESSO:
            self.status = self.Status.DISPONIVEL
        self.save(update_fields=['ativo', 'status'])
        return self.solicitacoes.filter(status_pedido='PENDENTE').update(
            status_pedido='RECUSADO',
            observacao_ong=MSG_PET_INDISPONIVEL,
            atualizado_em=timezone.now(),
        )

    @property
    def foto_url(self):
        # Fallback para quando a ONG não envia foto
        if self.foto:
            return self.foto.url
        return static('img/pet-padrao.svg')

    @property
    def idade_formatada(self):
        anos, meses = divmod(self.idade_meses, 12)
        partes = []
        if anos:
            partes.append(f'{anos} ano' + ('s' if anos > 1 else ''))
        if meses:
            partes.append(f'{meses} ' + ('meses' if meses > 1 else 'mês'))
        return ' e '.join(partes) or 'Menos de 1 mês'

    @property
    def is_srd(self):
        return self.raca.strip().upper() in ('', 'SRD', 'VIRA-LATA', 'SEM RAÇA DEFINIDA')

    @property
    def pode_receber_solicitacao(self):
        return self.ativo and self.status != self.Status.ADOTADO
