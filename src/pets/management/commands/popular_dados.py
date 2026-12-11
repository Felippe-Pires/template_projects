"""
Cria dados fictícios para demonstração do PataAmiga.

Uso:
    python manage.py popular_dados            # cria tudo (se ainda não existir)
    python manage.py popular_dados --limpar   # apaga os dados de demo e cria de novo

A senha das contas vem da variável SENHA_DEMO do .env.
"""
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from adocoes.models import SolicitacaoAdocao
from pataamiga.integracoes import TEMPERAMENTO_SRD
from pets.models import Pet
from usuarios.models import Usuario

ONG = Usuario.TipoUsuario.ONG_ADMIN
ADOTANTE = Usuario.TipoUsuario.ADOTANTE

# CEPs reais (conferidos no ViaCEP), pessoas e ONGs fictícias
USUARIOS = [
    {
        'email': 'ong@example.com', 'nome': 'ONG Patas do Bem', 'tipo_usuario': ONG,
        'telefone': '(61) 3333-0101', 'cep': '70297-400', 'logradouro': 'SHCS EQ Quadra 414/415',
        'bairro': 'Asa Sul', 'cidade': 'Brasília', 'uf': 'DF',
    },
    # Segunda ONG, em outro estado, só para o filtro por cidade/UF ter o que mostrar
    {
        'email': 'amigofiel@example.com', 'nome': 'Abrigo Amigo Fiel', 'tipo_usuario': ONG,
        'telefone': '(62) 3222-0202', 'cep': '74003-010',
        'logradouro': 'Praça Doutor Pedro Ludovico Teixeira', 'bairro': 'Setor Central',
        'cidade': 'Goiânia', 'uf': 'GO',
    },
    {
        'email': 'ana@example.com', 'nome': 'Ana Clara Souza', 'tipo_usuario': ADOTANTE,
        'telefone': '(61) 98888-0001', 'cep': '70040-010', 'logradouro': 'SBN Quadra 1',
        'bairro': 'Asa Norte', 'cidade': 'Brasília', 'uf': 'DF',
    },
    {
        'email': 'bruno@example.com', 'nome': 'Bruno Henrique Lima', 'tipo_usuario': ADOTANTE,
        'telefone': '(61) 98888-0002', 'cep': '71908-720', 'logradouro': 'Rua das Pitangueiras',
        'bairro': 'Norte (Águas Claras)', 'cidade': 'Brasília', 'uf': 'DF',
    },
]

C, G, O = Pet.Especie.CAO, Pet.Especie.GATO, Pet.Especie.OUTRO
P, M, GR = Pet.Porte.PEQUENO, Pet.Porte.MEDIO, Pet.Porte.GRANDE

# (nome, espécie, raça, idade em meses, porte, vacina em dia, castrado,
#  descrição, e-mail da ONG, cadastrado há X dias, ativo)
PETS = [
    ('Paçoca', C, 'SRD', 24, M, True, True,
     'Caramelo clássico, adora passear e se dá muito bem com crianças.', 'ong@example.com', 15, True),
    ('Thor', C, 'Labrador Retriever', 36, GR, True, True,
     'Brincalhão e cheio de energia. Ideal para casa com quintal.', 'ong@example.com', 30, True),
    ('Mel', C, 'Golden Retriever', 60, GR, True, True,
     'Calma e carinhosa, ótima companhia para a família toda.', 'ong@example.com', 90, True),
    ('Bidu', C, 'Beagle', 18, M, True, False,
     'Curioso e farejador profissional. Precisa de passeios todos os dias.', 'ong@example.com', 12, True),
    ('Luna', G, 'SRD', 8, P, True, False,
     'Filhote resgatada da rua, já usa a caixinha de areia direitinho.', 'ong@example.com', 50, True),
    ('Nina', G, 'Siamês', 30, P, True, True,
     'Conversadeira e muito apegada aos tutores.', 'ong@example.com', 100, True),
    ('Frajola', G, 'SRD', 48, P, False, True,
     'Tranquilo, adora dormir no sol. Vacinas sendo atualizadas pela ONG.', 'ong@example.com', 45, True),
    ('Caramelo', C, 'SRD', 96, GR, True, True,
     'Idoso e muito dócil. Procura um lar calmo para curtir a melhor idade.', 'ong@example.com', 60, True),
    ('Pipoca', O, 'Coelho Mini Lop', 12, P, False, False,
     'Coelha dócil, acostumada com colo e com a rotina de apartamento.', 'ong@example.com', 8, True),
    ('Amora', C, 'Shih Tzu', 84, P, True, True,
     'Companheira e tranquila, perfeita para apartamento.', 'ong@example.com', 20, True),
    ('Simba', G, 'Maine Coon', 20, M, True, True,
     'Grandão e gentil, convive bem com outros gatos.', 'amigofiel@example.com', 20, True),
    ('Pretinha', G, 'SRD', 14, P, True, True,
     'Esperta e independente, mas adora um carinho no fim do dia.', 'amigofiel@example.com', 35, True),
    ('Toddy', C, 'SRD', 5, P, False, False,
     'Filhote! Ainda vai tomar a segunda dose da vacina.', 'amigofiel@example.com', 4, True),
    ('Bob', C, 'Border Collie', 40, M, True, True,
     'Muito inteligente, aprende comandos rapidinho. Precisa de espaço.', 'amigofiel@example.com', 25, True),
    # Exemplo de exclusão lógica: some do site, mas continua no banco
    ('Fumaça', G, 'Persa', 84, P, True, True,
     'Pelagem longa, precisa de escovação frequente. (Transferido para outro abrigo.)',
     'amigofiel@example.com', 70, False),
]

# (adotante, pet, há X dias, ação, observação da ONG, mensagem)
# A ordem importa: as aprovações recusam automaticamente os pedidos concorrentes.
SOLICITACOES = [
    ('ana@example.com', 'Nina', 75, None, '',
     'Moro em apartamento telado e já tive gatos. Trabalho em home office.'),
    ('bruno@example.com', 'Nina', 72, 'aprovar', 'Visita feita e tudo certo. Boas-vindas, Nina!',
     'Sempre quis um siamês. Minha casa tem telas em todas as janelas.'),
    ('ana@example.com', 'Mel', 40, 'aprovar', 'Família aprovada após entrevista.',
     'Temos quintal grande e duas crianças que amam cachorros.'),
    ('bruno@example.com', 'Luna', 25, 'recusar', 'No momento a Luna precisa de um lar com outro gato filhote.',
     'Gostaria de adotar a Luna para fazer companhia para a Nina.'),
    ('bruno@example.com', 'Frajola', 5, None, '',
     'Procuro um gato mais tranquilo para casa. Tenho experiência com adultos.'),
    ('ana@example.com', 'Thor', 3, None, '',
     'Tenho quintal e costumo correr todo dia, acho que o Thor ia adorar.'),
    ('bruno@example.com', 'Thor', 2, None, '',
     'Moro em casa com quintal e trabalho perto, consigo passear com ele duas vezes por dia.'),
    ('ana@example.com', 'Simba', 1, None, '',
     'Vi o Simba no Instagram do abrigo e me apaixonei. Posso buscar em Goiânia.'),
]


class Command(BaseCommand):
    help = 'Cria contas de teste (ONGs e adotantes), pets e solicitações para demonstração.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--limpar',
            action='store_true',
            help='Apaga os dados de demonstração existentes antes de criar de novo.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        emails = [u['email'] for u in USUARIOS]
        existentes = Usuario.objects.filter(email__in=emails)

        if existentes.exists():
            if not options['limpar']:
                self.stdout.write(self.style.WARNING(
                    'Os dados de demonstração já existem. Use --limpar para recriar.'
                ))
                return
            self._limpar(existentes)

        agora = timezone.now()
        usuarios = self._criar_usuarios()
        pets = self._criar_pets(usuarios, agora)
        total_solicitacoes = self._criar_solicitacoes(usuarios, pets, agora)

        self.stdout.write(self.style.SUCCESS(
            f'Pronto! {len(usuarios)} usuários, {len(pets)} pets e {total_solicitacoes} solicitações criados.'
        ))
        self.stdout.write('Contas de teste (senha = valor de SENHA_DEMO no .env):')
        for u in USUARIOS:
            self.stdout.write(f"  - {u['email']:<24} {u['tipo_usuario']}")

    def _limpar(self, usuarios):
        # A ordem importa por causa do on_delete=PROTECT (solicitações -> pets -> usuários)
        solicitacoes, _ = SolicitacaoAdocao.objects.filter(
            Q(adotante__in=usuarios) | Q(pet__ong__in=usuarios)
        ).delete()
        pets, _ = Pet.objects.filter(ong__in=usuarios).delete()
        contas, _ = usuarios.delete()
        self.stdout.write(
            f'Dados antigos removidos: {contas} usuários, {pets} pets e {solicitacoes} solicitações.'
        )

    def _criar_usuarios(self):
        usuarios = {}
        for dados in USUARIOS:
            dados = dados.copy()
            email = dados.pop('email')
            usuarios[email] = Usuario.objects.create_user(email=email, password=settings.SENHA_DEMO, **dados)
        return usuarios

    def _criar_pets(self, usuarios, agora):
        pets = {}
        for (nome, especie, raca, idade, porte, vacina, castrado,
             descricao, email_ong, dias, ativo) in PETS:
            pet = Pet.objects.create(
                nome=nome, especie=especie, raca=raca, idade_meses=idade, porte=porte,
                vacina_em_dia=vacina, castrado=castrado, descricao=descricao,
                ong=usuarios[email_ong], ativo=ativo,
                temperamento=TEMPERAMENTO_SRD if raca == 'SRD' else '',
            )
            # auto_now_add ignora o valor no create, então ajustamos a data depois
            Pet.objects.filter(pk=pet.pk).update(criado_em=agora - timedelta(days=dias))
            pets[nome] = pet
        return pets

    def _criar_solicitacoes(self, usuarios, pets, agora):
        for email, nome_pet, dias, acao, observacao, mensagem in SOLICITACOES:
            solicitacao = SolicitacaoAdocao.objects.create(
                adotante=usuarios[email],
                pet=pets[nome_pet],
                mensagem_interesse=mensagem,
            )
            if acao == 'aprovar':
                solicitacao.aprovar(observacao)
            elif acao == 'recusar':
                solicitacao.recusar(observacao)

            data = agora - timedelta(days=dias)
            # pedidos decididos "foram analisados" dois dias depois de enviados
            atualizado = data + timedelta(days=2) if acao else data
            SolicitacaoAdocao.objects.filter(pk=solicitacao.pk).update(
                data_solicitacao=data, atualizado_em=atualizado,
            )
            if acao == 'aprovar':
                # os pedidos recusados automaticamente ficam com a mesma data da aprovação
                SolicitacaoAdocao.objects.filter(
                    pet=pets[nome_pet], status_pedido=SolicitacaoAdocao.StatusPedido.RECUSADO,
                ).update(atualizado_em=atualizado)
        return len(SOLICITACOES)
