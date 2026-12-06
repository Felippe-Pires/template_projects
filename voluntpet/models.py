from django.db import models


class Voluntario(models.Model):
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao", on_delete=models.PROTECT, related_name="voluntarios"
    )
    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    disponibilidade = models.CharField(max_length=200, blank=True)
    ativo = models.BooleanField(default=True)
    area = models.CharField(max_length=60, blank=True)
    habilidades = models.TextField(blank=True)
    periodo = models.CharField(max_length=20, blank=True)
    observacoes = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Voluntário"

    def _str_(self):
        return self.nome


class Tarefa(models.Model):
    STATUS = [
        ("pendente", "Pendente"),
        ("andamento", "Em andamento"),
        ("concluida", "Concluída"),
    ]

    organizacao = models.ForeignKey(
        "organizacoes.Organizacao", on_delete=models.PROTECT, related_name="tarefas"
    )
    voluntario = models.ForeignKey(
        Voluntario, on_delete=models.SET_NULL, null=True, blank=True, related_name="tarefas"
    )
    animal = models.ForeignKey(
        "animais.Animal", on_delete=models.SET_NULL, null=True, blank=True, related_name="tarefas"
    )
    titulo = models.CharField(max_length=150)
    descricao = models.TextField(blank=True)
    data = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="pendente")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def _str_(self):
        return self.titulo