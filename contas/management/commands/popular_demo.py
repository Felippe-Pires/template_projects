import os
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from ajudapet.models import Doador, Movimentacao, Produto
from animais.models import Animal
from contas.models import Perfil
from organizacoes.models import Organizacao
from petcare.models import RegistroSaude


class Command(BaseCommand):
    help = "Cria dados de demonstração e contas de teste"

    def handle(self, *args, **options):
        senha = os.environ.get("DEMO_PASSWORD", "Demo@2026")
        User = get_user_model()
        hoje = date.today()

        dados_orgs = [
            ("Patas Amigas", "São Paulo", "SP", "01001000", "Praça da Sé", "Sé"),
            ("Lar dos Bichos", "Campinas", "SP", "13010111", "Rua Barão de Jaguara", "Centro"),
        ]
        orgs = []
        for nome, cidade, uf, cep, rua, bairro in dados_orgs:
            org, _ = Organizacao.objects.get_or_create(
                nome=nome,
                defaults={
                    "email": f"contato@{nome.split()[0].lower()}.org",
                    "telefone": "(11) 99999-0000",
                    "cep": cep, "rua": rua, "bairro": bairro,
                    "cidade": cidade, "estado": uf,
                },
            )
            orgs.append(org)

        contas = [
            ("admin_demo", "admin@petgestao.com", "Administrador Demo", "admin", None),
            ("ong_patas", "patas@petgestao.com", "Responsável Patas Amigas", "ong", orgs[0]),
            ("ong_lar", "lar@petgestao.com", "Responsável Lar dos Bichos", "ong", orgs[1]),
        ]
        for username, email, nome, tipo, org in contas:
            user, criado = User.objects.get_or_create(
                username=username, defaults={"email": email, "first_name": nome}
            )
            if criado:
                user.set_password(senha)
                user.save()
            Perfil.objects.get_or_create(usuario=user, defaults={"tipo": tipo, "organizacao": org})

        for u in User.objects.filter(is_superuser=True):
            Perfil.objects.get_or_create(usuario=u, defaults={"tipo": "admin"})

        animais_por_org = [
            [("Thor", "cao", "Vira-lata", 36, "abrigado"), ("Mel", "gato", "SRD", 18, "lar_temporario"),
             ("Bob", "cao", "Labrador", 60, "adotado"), ("Luna", "gato", "Siamês", 8, "abrigado")],
            [("Nina", "cao", "Poodle", 24, "abrigado"), ("Simba", "gato", "SRD", 30, "abrigado"),
             ("Fred", "cao", "Beagle", 12, "lar_temporario")],
        ]
        for org, lista in zip(orgs, animais_por_org):
            for i, (nome, especie, raca, meses, situacao) in enumerate(lista):
                animal, criado = Animal.objects.get_or_create(
                    organizacao=org, nome=nome,
                    defaults={"especie": especie, "raca": raca, "idade_meses": meses, "situacao": situacao},
                )
                if criado:
                    RegistroSaude.objects.create(
                        animal=animal, tipo="vacina", descricao="V10",
                        data=hoje - timedelta(days=60),
                        data_retorno=hoje + timedelta(days=[-5, 3, 40, 90][i % 4]),
                    )
                    RegistroSaude.objects.create(
                        animal=animal, tipo="consulta", descricao="Check-up geral",
                        data=hoje - timedelta(days=20),
                    )

        for org in orgs:
            doador, _ = Doador.objects.get_or_create(
                organizacao=org, nome="Mercado Bom Preço", defaults={"telefone": "(11) 3333-0000"}
            )
            for nome, unidade, minimo, entrada in [("Ração adulto", "kg", 10, 6), ("Areia sanitária", "pct", 5, 20)]:
                produto, criado = Produto.objects.get_or_create(
                    organizacao=org, nome=nome, defaults={"unidade": unidade, "estoque_minimo": minimo}
                )
                if criado:
                    Movimentacao.objects.create(
                        produto=produto, tipo="entrada", quantidade=entrada,
                        data=hoje - timedelta(days=10), doador=doador, observacao="Doação",
                    )

        self.stdout.write(self.style.SUCCESS("Dados de demonstração prontos."))
        self.stdout.write("Contas de teste (senha definida por DEMO_PASSWORD, padrão Demo@2026):")
        for username, email, *_ in contas:
            self.stdout.write(f"  {email}  (usuário: {username})")