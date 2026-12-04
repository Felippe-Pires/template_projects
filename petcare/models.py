from django.db import models


class RegistroSaude(models.Model):
    TIPOS = [
        ("vacina", "Vacina"),
        ("consulta", "Consulta"),
        ("medicamento", "Medicamento"),
    ]

    animal = models.ForeignKey(
        "animais.Animal",
        on_delete=models.CASCADE,
        related_name="registros_saude",
    )
    tipo = models.CharField(max_length=15, choices=TIPOS)
    descricao = models.CharField("Descrição", max_length=150)
    data = models.DateField()
    data_retorno = models.DateField("Data de retorno", null=True, blank=True)
    observacoes = models.TextField("Observações", blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data"]

    def _str_(self):
        return f"{self.get_tipo_display()} - {self.animal.nome}"
