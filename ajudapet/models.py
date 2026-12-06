from datetime import date

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum


class Doador(models.Model):
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao", on_delete=models.PROTECT, related_name="doadores"
    )
    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name_plural = "Doadores"

    def _str_(self):
        return self.nome


class Produto(models.Model):
    UNIDADES = [("un", "Unidade"), ("kg", "Quilo"), ("l", "Litro"), ("pct", "Pacote")]

    organizacao = models.ForeignKey(
        "organizacoes.Organizacao", on_delete=models.PROTECT, related_name="produtos"
    )
    nome = models.CharField(max_length=100)
    unidade = models.CharField(max_length=5, choices=UNIDADES, default="un")
    estoque_minimo = models.PositiveIntegerField(default=0)
    categoria = models.CharField(max_length=40, blank=True)
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["nome"]

    def _str_(self):
        return self.nome

    def saldo(self):
        entradas = (
            self.movimentacoes.filter(tipo="entrada", status="recebida")
            .aggregate(t=Sum("quantidade"))["t"]
            or 0
        )
        saidas = self.movimentacoes.filter(tipo="saida").aggregate(t=Sum("quantidade"))["t"] or 0
        return entradas - saidas


class Movimentacao(models.Model):
    TIPOS = [("entrada", "Entrada"), ("saida", "Saída")]
    STATUS = [("recebida", "Recebida"), ("pendente", "Pendente")]

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="movimentacoes")
    tipo = models.CharField(max_length=10, choices=TIPOS)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    data = models.DateField(default=date.today)
    doador = models.ForeignKey(
        Doador, on_delete=models.SET_NULL, null=True, blank=True, related_name="doacoes"
    )
    observacao = models.CharField(max_length=200, blank=True)
    doador_nome = models.CharField(max_length=150, blank=True)
    tipo_doacao = models.CharField(max_length=30, blank=True)
    descricao = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="recebida")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data", "-id"]
        verbose_name = "Movimentação"
        verbose_name_plural = "Movimentações"

    def _str_(self):
        return f"{self.get_tipo_display()} - {self.produto.nome}"