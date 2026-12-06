from django.db import models


class Animal(models.Model):
    ESPECIES = [("cao", "Cão"), ("gato", "Gato"), ("outro", "Outro")]
    SITUACOES = [
        ("abrigado", "Abrigado"),
        ("lar_temporario", "Em lar temporário"),
        ("adotado", "Adotado"),
    ]

    SEXOS = [("macho", "Macho"), ("femea", "Fêmea")]
    PORTES =[("pequeno", "Pequeno"), ("medio", "Médio"), ("grande", "Grande")]

    organizacao = models.ForeignKey(
        "organizacoes.Organizacao",
        on_delete=models.PROTECT,
        related_name="animais",
    )
    nome = models.CharField(max_length=100)
    especie = models.CharField(max_length=10, choices=ESPECIES)
    raca = models.CharField(max_length=100, blank=True)
    idade_meses = models.PositiveIntegerField(null=True, blank=True)
    sexo = models.CharField(max_length=10, choices=SEXOS, blank=True)
    porte = models.CharField(max_length=10, choices=PORTES, blank=True)
    observacoes = models.TextField(blank=True)
    situacao = models.CharField(max_length=20, choices=SITUACOES, default="abrigado")
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome
