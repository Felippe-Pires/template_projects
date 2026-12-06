f"""Testes automáticos da API do PetGestão (item 13).

Rodar com:  python manage.py test api -v 2
"""
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient, APITestCase

from animais.models import Animal
from contas.models import Perfil
from organizacoes.models import Organizacao

User = get_user_model()


def criar_organizacao(nome, cnpj):
    return Organizacao.objects.create(
        nome=nome,
        cnpj=cnpj,
        email=f"{nome.lower().replace(' ', '')}@teste.com",
        telefone="11999999999",
        cep="01001000",
        rua="Rua de Teste",
        bairro="Centro",
        cidade="Sao Paulo",
        estado="SP",
    )


def criar_usuario_ong(username, organizacao):
    usuario = User.objects.create_user(username=username, password="Senha@12345")
    Perfil.objects.create(usuario=usuario, tipo="ong", organizacao=organizacao)
    return usuario


def cliente_autenticado(usuario):
    """Cliente que usa o token no cabeçalho 'Bearer', como o front faz."""
    token, _ = Token.objects.get_or_create(user=usuario)
    cliente = APIClient()
    cliente.credentials(HTTP_AUTHORIZATION=f"Bearer {token.key}")
    return cliente


def itens(resposta):
    dados = resposta.json()
    return dados["results"] if isinstance(dados, dict) and "results" in dados else dados


class BaseTeste(APITestCase):
    def setUp(self):
        self.org_a = criar_organizacao("Patas Amigas", "11111111000111")
        self.org_b = criar_organizacao("Lar dos Gatos", "22222222000122")
        self.user_a = criar_usuario_ong("ong_a", self.org_a)
        self.user_b = criar_usuario_ong("ong_b", self.org_b)
        self.api_a = cliente_autenticado(self.user_a)
        self.api_b = cliente_autenticado(self.user_b)
        self.animal_a = Animal.objects.create(
            organizacao=self.org_a, nome="Rex", especie="cao", raca="SRD", idade_meses=24
        )
        self.animal_b = Animal.objects.create(
            organizacao=self.org_b, nome="Mimi", especie="gato", raca="SRD", idade_meses=12
        )


class AutenticacaoTeste(BaseTeste):
    def test_sem_login_nao_acessa_a_api(self):
        resposta = APIClient().get("/api/animais/")
        self.assertIn(resposta.status_code, (401, 403))

    def test_token_invalido_e_recusado(self):
        cliente = APIClient()
        cliente.credentials(HTTP_AUTHORIZATION="Bearer token-que-nao-existe")
        self.assertIn(cliente.get("/api/animais/").status_code, (401, 403))

    def test_token_bearer_valido_acessa(self):
        self.assertEqual(self.api_a.get("/api/animais/").status_code, 200)

    def test_swagger_esta_disponivel(self):
        self.assertEqual(APIClient().get("/api/schema/").status_code, 200)


class IsolamentoEntreOngsTeste(BaseTeste):
    def test_ong_ve_apenas_os_proprios_animais(self):
        nomes = [a["nome"] for a in itens(self.api_a.get("/api/animais/"))]
        self.assertEqual(nomes, ["Rex"])

    def test_ong_nao_acessa_animal_de_outra_ong(self):
        resposta = self.api_a.get(f"/api/animais/{self.animal_b.pk}/")
        self.assertEqual(resposta.status_code, 404)

    def test_ong_nao_altera_animal_de_outra_ong(self):
        resposta = self.api_a.patch(
            f"/api/animais/{self.animal_b.pk}/", {"nome": "Invadido"}, format="json"
        )
        self.assertEqual(resposta.status_code, 404)
        self.animal_b.refresh_from_db()
        self.assertEqual(self.animal_b.nome, "Mimi")

    def test_ong_nao_exclui_animal_de_outra_ong(self):
        resposta = self.api_a.delete(f"/api/animais/{self.animal_b.pk}/")
        self.assertEqual(resposta.status_code, 404)
        self.assertTrue(Animal.objects.filter(pk=self.animal_b.pk).exists())


class AnimaisTeste(BaseTeste):
    def test_criar_animal_fica_na_organizacao_do_usuario(self):
        resposta = self.api_a.post(
            "/api/animais/",
            {
                "nome": "Thor",
                "especie": "cao",
                "raca": "Labrador",
                "idade_meses": 36,
                "situacao": "abrigado",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, 201, resposta.content)
        self.assertEqual(Animal.objects.get(nome="Thor").organizacao_id, self.org_a.pk)

    def test_ong_nao_consegue_criar_animal_em_outra_organizacao(self):
        resposta = self.api_a.post(
            "/api/animais/",
            {
                "nome": "Intruso",
                "especie": "gato",
                "raca": "SRD",
                "idade_meses": 6,
                "situacao": "abrigado",
                "organizacao": self.org_b.pk,
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, 201, resposta.content)
        self.assertEqual(Animal.objects.get(nome="Intruso").organizacao_id, self.org_a.pk)

    def test_editar_e_excluir_animal_proprio(self):
        url = f"/api/animais/{self.animal_a.pk}/"
        self.assertEqual(self.api_a.patch(url, {"nome": "Rex Jr"}, format="json").status_code, 200)
        self.animal_a.refresh_from_db()
        self.assertEqual(self.animal_a.nome, "Rex Jr")
        self.assertEqual(self.api_a.delete(url).status_code, 204)


class AjudaPetTeste(BaseTeste):
    def doar(self, cliente, **extra):
        dados = {
            "doador_nome": "Maria",
            "tipo_doacao": "Ração",
            "descricao": "Ração para cães",
            "quantidade": 10,
            "unidade": "kg",
            "data": date.today().isoformat(),
            "status": "recebida",
        }
        dados.update(extra)
        return cliente.post("/api/ajudapet/doacoes/", dados, format="json")

    def saldo(self, cliente, nome):
        for produto in itens(cliente.get("/api/ajudapet/estoque/")):
            if produto["nome"] == nome:
                return produto["saldo"]
        return None

    def test_doacao_recebida_soma_no_estoque(self):
        resposta = self.doar(self.api_a)
        self.assertEqual(resposta.status_code, 201, resposta.content)
        self.assertEqual(self.saldo(self.api_a, "Ração para cães"), 10)

    def test_doacao_pendente_nao_soma_no_estoque(self):
        self.doar(self.api_a, status="pendente")
        self.assertEqual(self.saldo(self.api_a, "Ração para cães"), 0)

    def test_estoque_nao_vaza_para_outra_ong(self):
        self.doar(self.api_a)
        self.assertIsNone(self.saldo(self.api_b, "Ração para cães"))

    def test_doacao_com_quantidade_zero_e_recusada(self):
        self.assertEqual(self.doar(self.api_a, quantidade=0).status_code, 400)

    def test_saida_maior_que_o_saldo_e_recusada(self):
        self.doar(self.api_a)
        produto = itens(self.api_a.get("/api/ajudapet/estoque/"))[0]
        resposta = self.api_a.post(
            "/api/ajudapet/movimentacoes/",
            {"produto": produto["id"], "tipo": "saida", "quantidade": 999},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)


class PetCareTeste(BaseTeste):
    def registro(self, animal, **extra):
        dados = {
            "animal": animal.pk,
            "tipo": "consulta",
            "descricao": "Consulta de rotina",
            "data": date.today().isoformat(),
            "responsavel": "Dra. Camila",
            "status": "pendente",
        }
        dados.update(extra)
        return dados

    def test_registrar_cuidado(self):
        resposta = self.api_a.post("/api/petcare/", self.registro(self.animal_a), format="json")
        self.assertEqual(resposta.status_code, 201, resposta.content)
        self.assertEqual(resposta.json()["animal_nome"], "Rex")

    def test_retorno_antes_da_data_e_recusado(self):
        antes = (date.today() - timedelta(days=3)).isoformat()
        resposta = self.api_a.post(
            "/api/petcare/", self.registro(self.animal_a, data_retorno=antes), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_nao_registra_cuidado_para_animal_de_outra_ong(self):
        resposta = self.api_a.post("/api/petcare/", self.registro(self.animal_b), format="json")
        self.assertEqual(resposta.status_code, 400)

    def test_ong_nao_ve_cuidados_de_outra_ong(self):
        self.api_b.post("/api/petcare/", self.registro(self.animal_b), format="json")
        self.assertEqual(len(itens(self.api_a.get("/api/petcare/"))), 0)