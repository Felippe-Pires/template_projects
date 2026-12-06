from django.db import models


class RegistroSaude(models.Model):
    TIPOS = [
        ("vacina", "Vacina"),
        ("consulta", "Consulta"),
        ("medicamento", "Medicamento"),
        ("retorno", "Retorno"),
    ]
    STATUS = [("pendente", "Pendente"), ("concluido", "Concluído")]

    animal = models.ForeignKey(
        "animais.Animal",
        on_delete=models.CASCADE,
        related_name="registros_saude",
    )
    tipo = models.CharField(max_length=15, choices=TIPOS)
    descricao = models.CharField("Descrição", max_length=150)
    data = models.DateField()
    data_retorno = models.DateField("Data de retorno", null=True, blank=True)
    responsavel = models.CharField("Responsável", max_length=100, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="pendente")
    observacoes = models.TextField("Observações", blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data"]

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.animal.nome}"
    