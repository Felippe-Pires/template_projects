from datetime import date

from django.db import models


class Acolhedor(models.Model):
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao", on_delete=models.PROTECT, related_name="acolhedores"
    )
    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    cep = models.CharField(max_length=9, blank=True)
    rua = models.CharField(max_length=150, blank=True)
    bairro = models.CharField(max_length=100, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    estado = models.CharField(max_length=2, blank=True)
    capacidade = models.PositiveIntegerField(default=1)
    ativo = models.BooleanField(default=True)
    endereco = models.CharField(max_length=200, blank=True)
    tipo_animais = models.CharField(max_length=40, blank=True)
    observacoes = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name_plural = "Acolhedores"

    def _str_(self):
        return self.nome


class Acolhimento(models.Model):
    SITUACOES = [("ativo", "Ativo"), ("encerrado", "Encerrado")]

    animal = models.ForeignKey(
        "animais.Animal", on_delete=models.CASCADE, related_name="acolhimentos"
    )
    acolhedor = models.ForeignKey(
        Acolhedor, on_delete=models.CASCADE, related_name="acolhimentos"
    )
    data_inicio = models.DateField(default=date.today)
    data_prevista_fim = models.DateField(null=True, blank=True)
    data_fim = models.DateField(null=True, blank=True)
    situacao = models.CharField(max_length=10, choices=SITUACOES, default="ativo")
    observacoes = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_inicio", "-id"]
        verbose_name = "Acolhimento"

    def _str_(self):
        return f"{self.animal.nome} com {self.acolhedor.nome}"