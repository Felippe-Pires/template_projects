from django.conf import settings
from django.db import models


class Perfil(models.Model):
    TIPOS = [
        ("admin", "Administrador da plataforma"),
        ("ong", "Responsável pela ONG"),
    ]

    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPOS, default="ong")
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    def _str_(self):
        return f"{self.usuario.username} ({self.get_tipo_display()})"