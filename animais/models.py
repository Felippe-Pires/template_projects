from django.db import models


class Animal(models.Model):
    ESPECIES = [("cao", "Cão"), ("gato", "Gato"), ("outro", "Outro")]
    SITUACOES = [
        ("abrigado", "Abrigado"),
        ("lar_temporario", "Em lar temporário"),
        ("adotado", "Adotado"),
    ]

    organizacao = models.ForeignKey(
        "organizacoes.Organizacao",
        on_delete=models.PROTECT,
        related_name="animais",
    )
    nome = models.CharField(max_length=100)
    especie = models.CharField(max_length=10, choices=ESPECIES)
    raca = models.CharField(max_length=100, blank=True)
    idade_meses = models.PositiveIntegerField(null=True, blank=True)
    situacao = models.CharField(max_length=20, choices=SITUACOES, default="abrigado")
    criado_em = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return self.nome
