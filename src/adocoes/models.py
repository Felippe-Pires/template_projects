from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone

from pets.models import Pet

MSG_PET_JA_ADOTADO = 'Este pet foi adotado por outra família. Obrigado pelo interesse!'


class SolicitacaoAdocao(models.Model):

    class StatusPedido(models.TextChoices):
        PENDENTE = 'PENDENTE', 'Pendente'
        APROVADO = 'APROVADO', 'Aprovado'
        RECUSADO = 'RECUSADO', 'Recusado'

    adotante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='solicitacoes',
        limit_choices_to={'tipo_usuario': 'ADOTANTE'},
    )
    # PROTECT: pet com histórico de solicitações não pode ser apagado, só inativado
    pet = models.ForeignKey(Pet, on_delete=models.PROTECT, related_name='solicitacoes')
    mensagem_interesse = models.TextField(
        'por que você quer adotar?',
        max_length=1000,
        help_text='Conte um pouco sobre sua rotina, sua casa e experiência com animais.',
    )
    data_solicitacao = models.DateTimeField('data da solicitação', auto_now_add=True)
    status_pedido = models.CharField(
        'status do pedido',
        max_length=8,
        choices=StatusPedido.choices,
        default=StatusPedido.PENDENTE,
    )
    observacao_ong = models.TextField('observação da ONG', blank=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'solicitação de adoção'
        verbose_name_plural = 'solicitações de adoção'
        ordering = ['-data_solicitacao']
        constraints = [
            # O mesmo adotante não pode ter dois pedidos pendentes para o mesmo pet
            models.UniqueConstraint(
                fields=['adotante', 'pet'],
                condition=Q(status_pedido='PENDENTE'),
                name='uma_solicitacao_pendente_por_pet',
                violation_error_message='Você já tem uma solicitação pendente para este pet.',
            ),
        ]

    def __str__(self):
        return f'{self.adotante.nome} -> {self.pet.nome} ({self.get_status_pedido_display()})'

    def get_absolute_url(self):
        return reverse('adocoes:detalhe', args=[self.pk])

    def clean(self):
        if self.adotante_id and not self.adotante.is_adotante:
            raise ValidationError('Apenas usuários do tipo Adotante podem solicitar adoção.')
        if self._state.adding and self.pet_id and not self.pet.pode_receber_solicitacao:
            raise ValidationError('Este pet não está disponível para adoção.')

    def save(self, *args, **kwargs):
        nova = self._state.adding
        super().save(*args, **kwargs)
        # Primeiro pedido recebido: o pet passa a constar como "em processo"
        if nova and self.pet.status == Pet.Status.DISPONIVEL:
            self.pet.status = Pet.Status.EM_PROCESSO
            self.pet.save(update_fields=['status'])

    @transaction.atomic
    def aprovar(self, observacao=''):
        """
        Aprova o pedido, marca o pet como ADOTADO e recusa automaticamente os
        outros pedidos pendentes do mesmo pet. Retorna quantos foram recusados.
        """
        # Trava a linha do pet (no PostgreSQL) para duas aprovações simultâneas não passarem
        pet = Pet.objects.select_for_update().get(pk=self.pet_id)
        if self.status_pedido != self.StatusPedido.PENDENTE:
            raise ValidationError('Só é possível aprovar solicitações pendentes.')
        if pet.status == Pet.Status.ADOTADO:
            raise ValidationError('Este pet já foi adotado.')

        self.status_pedido = self.StatusPedido.APROVADO
        if observacao:
            self.observacao_ong = observacao
        self.save(update_fields=['status_pedido', 'observacao_ong', 'atualizado_em'])

        pet.status = Pet.Status.ADOTADO
        pet.save(update_fields=['status'])
        self.pet = pet

        concorrentes = SolicitacaoAdocao.objects.filter(
            pet=pet, status_pedido=self.StatusPedido.PENDENTE
        ).exclude(pk=self.pk)
        return concorrentes.update(
            status_pedido=self.StatusPedido.RECUSADO,
            observacao_ong=MSG_PET_JA_ADOTADO,
            atualizado_em=timezone.now(),
        )

    @transaction.atomic
    def recusar(self, observacao=''):
        """Recusa o pedido. Se não sobrar nenhum pendente, o pet volta a ficar disponível."""
        if self.status_pedido != self.StatusPedido.PENDENTE:
            raise ValidationError('Só é possível recusar solicitações pendentes.')

        self.status_pedido = self.StatusPedido.RECUSADO
        if observacao:
            self.observacao_ong = observacao
        self.save(update_fields=['status_pedido', 'observacao_ong', 'atualizado_em'])

        self._liberar_pet_se_nao_houver_pendentes(self.pet)

    @transaction.atomic
    def cancelar(self):
        """O adotante desiste de um pedido pendente (o registro é apagado)."""
        if self.status_pedido != self.StatusPedido.PENDENTE:
            raise ValidationError('Só é possível cancelar solicitações pendentes.')
        pet = self.pet
        self.delete()
        self._liberar_pet_se_nao_houver_pendentes(pet)

    @staticmethod
    def _liberar_pet_se_nao_houver_pendentes(pet):
        ainda_tem_pendente = pet.solicitacoes.filter(
            status_pedido=SolicitacaoAdocao.StatusPedido.PENDENTE
        ).exists()
        if pet.status == Pet.Status.EM_PROCESSO and not ainda_tem_pendente:
            pet.status = Pet.Status.DISPONIVEL
            pet.save(update_fields=['status'])
