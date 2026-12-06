from datetime import date, timedelta

from django.core.management.base import BaseCommand

from animais.models import Animal
from lar_temporario.models import Acolhedor, Acolhimento
from organizacoes.models import Organizacao
from voluntpet.models import Tarefa, Voluntario


class Command(BaseCommand):
    help = "Cria voluntários, tarefas e lares temporários de demonstração"

    def handle(self, *args, **options):
        hoje = date.today()
        for org in Organizacao.objects.all():
            vol1, _ = Voluntario.objects.get_or_create(
                organizacao=org, nome="Camila Souza",
                defaults={"telefone": "(11) 98888-0001", "email": "camila@exemplo.com",
                          "disponibilidade": "Sáb e dom, manhã"},
            )
            vol2, _ = Voluntario.objects.get_or_create(
                organizacao=org, nome="Rafael Lima",
                defaults={"telefone": "(11) 98888-0002", "disponibilidade": "Seg a sex, noite"},
            )
            animais = list(Animal.objects.filter(organizacao=org).order_by("id"))
            if animais:
                Tarefa.objects.get_or_create(
                    organizacao=org, titulo="Passeio e socialização",
                    defaults={"voluntario": vol1, "animal": animais[0],
                              "data": hoje + timedelta(days=1), "status": "pendente"},
                )
                Tarefa.objects.get_or_create(
                    organizacao=org, titulo="Limpeza dos canis",
                    defaults={"voluntario": vol2, "data": hoje, "status": "andamento"},
                )
            acolhedor, _ = Acolhedor.objects.get_or_create(
                organizacao=org, nome="Família Oliveira",
                defaults={"telefone": "(11) 97777-0001", "cidade": org.cidade,
                          "estado": org.estado, "capacidade": 2},
            )
            animal_lar = Animal.objects.filter(organizacao=org, situacao="lar_temporario").first()
            if animal_lar:
                Acolhimento.objects.get_or_create(
                    animal=animal_lar, acolhedor=acolhedor,
                    defaults={"data_inicio": hoje - timedelta(days=15),
                              "data_prevista_fim": hoje + timedelta(days=30), "situacao": "ativo"},
                )
        self.stdout.write(self.style.SUCCESS("Dados dos módulos prontos."))