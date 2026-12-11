from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from adocoes.models import SolicitacaoAdocao
from pets.models import Pet
from usuarios.models import Usuario

SENHA = 'senha-forte-123'


def criar_dados():
    ong = Usuario.objects.create_user(
        email='ong@teste.com', password=SENHA, nome='ONG Teste',
        tipo_usuario=Usuario.TipoUsuario.ONG_ADMIN, cidade='Brasília', uf='DF',
    )
    adotante = Usuario.objects.create_user(email='ana@teste.com', password=SENHA, nome='Ana')
    max_ = Pet.objects.create(
        nome='Max', especie='CAO', raca='Labrador Retriever', idade_meses=24, porte='GRANDE',
        temperamento='Brincalhão, dócil', ong=ong,
    )
    mia = Pet.objects.create(nome='Mia', especie='GATO', raca='SRD', idade_meses=10, porte='PEQUENO', ong=ong)
    adotado = Pet.objects.create(
        nome='Rex', especie='CAO', raca='SRD', idade_meses=60, porte='MEDIO', ong=ong, status=Pet.Status.ADOTADO,
    )
    inativo = Pet.objects.create(nome='Sumido', especie='CAO', raca='SRD', idade_meses=6, porte='PEQUENO', ong=ong, ativo=False)
    return ong, adotante, max_, mia, adotado, inativo


class AnimaisApiTests(APITestCase):
    def setUp(self):
        self.ong, self.adotante, self.max, self.mia, self.adotado, self.inativo = criar_dados()
        self.url = reverse('api:animal-list')

    def test_listagem_publica_segue_o_contrato(self):
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual({'count', 'next', 'previous', 'results'}, set(resposta.data))
        # pets inativos não aparecem
        self.assertEqual(resposta.data['count'], 3)
        animal = next(a for a in resposta.data['results'] if a['nome'] == 'Max')
        self.assertEqual(animal['especie'], 'Cão')
        self.assertEqual(animal['porte'], 'Grande')
        self.assertEqual(animal['temperamento'], 'Brincalhão, dócil')
        self.assertIs(animal['status_disponivel'], True)
        self.assertEqual(animal['abrigo_id'], self.ong.pk)

    def test_adotado_aparece_como_indisponivel(self):
        resposta = self.client.get(self.url)
        rex = next(a for a in resposta.data['results'] if a['nome'] == 'Rex')
        self.assertIs(rex['status_disponivel'], False)

    def test_filtros_aceitam_minusculas(self):
        resposta = self.client.get(self.url, {'especie': 'gato'})
        self.assertEqual([a['nome'] for a in resposta.data['results']], ['Mia'])
        resposta = self.client.get(self.url, {'especie': 'cao', 'porte': 'grande'})
        self.assertEqual([a['nome'] for a in resposta.data['results']], ['Max'])

    def test_filtro_disponivel_e_busca(self):
        resposta = self.client.get(self.url, {'disponivel': 'true'})
        self.assertEqual(resposta.data['count'], 2)
        resposta = self.client.get(self.url, {'search': 'labrador'})
        self.assertEqual(resposta.data['count'], 1)

    def test_detalhe_e_inativo_404(self):
        self.assertEqual(self.client.get(reverse('api:animal-detail', args=[self.max.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('api:animal-detail', args=[self.inativo.pk])).status_code, 404)

    def test_api_nao_aceita_escrita_em_animais(self):
        self.assertEqual(self.client.post(self.url, {'nome': 'X'}).status_code, 405)


class PedidosApiTests(APITestCase):
    def setUp(self):
        self.ong, self.adotante, self.max, self.mia, self.adotado, self.inativo = criar_dados()
        self.url = reverse('api:pedido-adocao-list')
        self.corpo = {
            'animal_id': self.max.pk,
            'nome_adotante': 'Ana Ferreira',
            'contacto_adotante': 'ana@email.com',
            'mensagem': 'Gostaria de conhecer o Max.',
        }

    def autenticar(self, email, senha=SENHA):
        resposta = self.client.post(reverse('api:token_obtain'), {'email': email, 'password': senha})
        self.assertEqual(resposta.status_code, 200, resposta.data)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {resposta.data["access"]}')

    def test_login_jwt_por_email_e_senha_errada(self):
        erro = self.client.post(reverse('api:token_obtain'), {'email': 'ana@teste.com', 'password': 'errada'})
        self.assertEqual(erro.status_code, 401)
        self.autenticar('ana@teste.com')

    def test_pedido_exige_autenticacao(self):
        self.assertEqual(self.client.post(self.url, self.corpo, format='json').status_code, 401)

    def test_ong_nao_pode_pedir_adocao(self):
        self.autenticar('ong@teste.com')
        self.assertEqual(self.client.post(self.url, self.corpo, format='json').status_code, 403)

    def test_cria_pedido_e_muda_status_do_pet(self):
        self.autenticar('ana@teste.com')
        resposta = self.client.post(self.url, self.corpo, format='json')
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual({'id', 'mensagem_sucesso', 'data_pedido'}, set(resposta.data))
        solicitacao = SolicitacaoAdocao.objects.get(pk=resposta.data['id'])
        self.assertEqual(solicitacao.adotante, self.adotante)
        self.assertIn('Ana Ferreira', solicitacao.mensagem_interesse)
        self.max.refresh_from_db()
        self.assertEqual(self.max.status, Pet.Status.EM_PROCESSO)

    def test_campos_de_contato_sao_opcionais(self):
        self.autenticar('ana@teste.com')
        resposta = self.client.post(self.url, {'animal_id': self.mia.pk, 'mensagem': 'Quero a Mia'}, format='json')
        self.assertEqual(resposta.status_code, 201, resposta.data)

    def test_validacoes_retornam_400(self):
        self.autenticar('ana@teste.com')
        self.assertEqual(self.client.post(self.url, {'animal_id': self.max.pk}, format='json').status_code, 400)
        self.assertEqual(self.client.post(self.url, {**self.corpo, 'animal_id': 9999}, format='json').status_code, 400)
        # pet inativo, adotado e pedido duplicado
        self.assertEqual(self.client.post(self.url, {**self.corpo, 'animal_id': self.inativo.pk}, format='json').status_code, 400)
        self.assertEqual(self.client.post(self.url, {**self.corpo, 'animal_id': self.adotado.pk}, format='json').status_code, 400)
        self.assertEqual(self.client.post(self.url, self.corpo, format='json').status_code, 201)
        self.assertEqual(self.client.post(self.url, self.corpo, format='json').status_code, 400)

    def test_listagem_so_mostra_pedidos_do_usuario_ou_da_ong(self):
        outra = Usuario.objects.create_user(email='bia@teste.com', password=SENHA, nome='Bia')
        SolicitacaoAdocao.objects.create(adotante=self.adotante, pet=self.max, mensagem_interesse='a')
        SolicitacaoAdocao.objects.create(adotante=outra, pet=self.mia, mensagem_interesse='b')

        self.autenticar('ana@teste.com')
        self.assertEqual(len(self.client.get(self.url).data), 1)
        self.autenticar('ong@teste.com')
        self.assertEqual(len(self.client.get(self.url).data), 2)
        self.autenticar('bia@teste.com')
        self.assertEqual(len(self.client.get(self.url).data), 1)

    def test_swagger_e_schema(self):
        self.assertEqual(self.client.get(reverse('api:schema')).status_code, 200)
        self.assertEqual(self.client.get(reverse('api:docs')).status_code, 200)


class IntegracoesExternasTests(TestCase):
    """APIs externas sempre simuladas: os testes nunca saem para a internet."""

    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        self.ong = Usuario.objects.create_user(
            email='o@t.com', password=SENHA, nome='ONG', tipo_usuario=Usuario.TipoUsuario.ONG_ADMIN,
            cidade='Brasília', uf='DF',
        )

    def pet(self, **kw):
        dados = dict(nome='Teste', especie='CAO', raca='Beagle', idade_meses=12, porte='MEDIO', ong=self.ong)
        dados.update(kw)
        return Pet(**dados)

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_raca_consulta_thedogapi_e_traduz(self, get):
        from pataamiga.integracoes import ResultadoEnriquecimento, enriquecer_pet
        get.return_value.json.return_value = [{'name': 'Beagle', 'temperament': 'Amiable, Gentle, Curious'}]
        pet = self.pet()
        self.assertEqual(enriquecer_pet(pet), ResultadoEnriquecimento.OK)
        self.assertEqual(pet.temperamento, 'Amigável, gentil, curioso')
        self.assertIn('thedogapi', get.call_args.args[0])

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_gato_usa_thecatapi(self, get):
        from pataamiga.integracoes import enriquecer_pet
        get.return_value.json.return_value = [{'temperament': 'Active, Social'}]
        enriquecer_pet(self.pet(especie='GATO', raca='Siamês'))
        self.assertIn('thecatapi', get.call_args.args[0])

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_srd_nao_chama_api(self, get):
        from pataamiga.integracoes import TEMPERAMENTO_SRD, ResultadoEnriquecimento, enriquecer_pet
        pet = self.pet(raca='SRD')
        self.assertEqual(enriquecer_pet(pet), ResultadoEnriquecimento.SRD)
        self.assertEqual(pet.temperamento, TEMPERAMENTO_SRD)
        get.assert_not_called()

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_timeout_nao_quebra(self, get):
        import requests as rq

        from pataamiga.integracoes import ResultadoEnriquecimento, enriquecer_pet
        get.side_effect = rq.Timeout()
        pet = self.pet()
        self.assertEqual(enriquecer_pet(pet), ResultadoEnriquecimento.INDISPONIVEL)
        self.assertEqual(pet.temperamento, '')

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_cadastro_de_pet_salva_mesmo_com_api_fora_do_ar(self, get):
        import requests as rq
        get.side_effect = rq.ConnectionError()
        self.client.force_login(self.ong)
        resposta = self.client.post(reverse('pets:criar'), {
            'nome': 'Bidu', 'especie': 'CAO', 'porte': 'MEDIO', 'raca': 'Beagle', 'idade_meses': 18,
        }, follow=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(Pet.objects.filter(nome='Bidu').exists())
        self.assertContains(resposta, 'fora do ar')

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_cadastro_de_pet_grava_temperamento(self, get):
        get.return_value.json.return_value = [{'temperament': 'Loyal, Playful'}]
        self.client.force_login(self.ong)
        self.client.post(reverse('pets:criar'), {
            'nome': 'Thor', 'especie': 'CAO', 'porte': 'GRANDE', 'raca': 'Boxer', 'idade_meses': 18,
        })
        self.assertEqual(Pet.objects.get(nome='Thor').temperamento, 'Leal, brincalhão')

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_viacep(self, get):
        get.return_value.json.return_value = {
            'cep': '70040-010', 'logradouro': 'SBN Quadra 1', 'bairro': 'Asa Norte', 'localidade': 'Brasília', 'uf': 'DF',
        }
        resposta = self.client.get(reverse('usuarios:cep', args=['70040010']))
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()['cidade'], 'Brasília')

    @mock.patch('pataamiga.integracoes.requests.get')
    def test_viacep_erros(self, get):
        import requests as rq
        self.assertEqual(self.client.get(reverse('usuarios:cep', args=['123'])).status_code, 400)
        get.return_value.json.return_value = {'erro': True}
        self.assertEqual(self.client.get(reverse('usuarios:cep', args=['99999999'])).status_code, 404)
        get.side_effect = rq.Timeout()
        self.assertEqual(self.client.get(reverse('usuarios:cep', args=['70040010'])).status_code, 503)
