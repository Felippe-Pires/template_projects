"""
Clientes das APIs externas do PataAmiga: ViaCEP e TheDogAPI / TheCatAPI.

Regra de ouro: uma API externa fora do ar NUNCA pode derrubar o cadastro.
Por isso toda falha de rede (timeout, DNS, HTTP != 200, JSON quebrado) é
registrada no log e vira um resultado "indisponível", nunca uma exceção.
As chaves vêm do settings (que lê o .env) e nunca ficam no código.
"""
import logging
import re

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

VIACEP_URL = 'https://viacep.com.br/ws/{cep}/json/'
THEDOGAPI_URL = 'https://api.thedogapi.com/v1/breeds/search'
THECATAPI_URL = 'https://api.thecatapi.com/v1/breeds/search'

TEMPERAMENTO_SRD = 'Personalidade única: cada vira-lata é um caso especial'
CACHE_CEP_SEGUNDOS = 60 * 60 * 24
CACHE_RACA_SEGUNDOS = 60 * 60 * 24 * 7


class ErroApiExterna(Exception):
    """A API externa não respondeu direito (timeout, fora do ar, resposta inválida)."""


def _get_json(url, *, params=None, headers=None):
    try:
        resposta = requests.get(
            url, params=params, headers=headers, timeout=settings.EXTERNAL_API_TIMEOUT
        )
        resposta.raise_for_status()
        return resposta.json()
    except (requests.RequestException, ValueError) as erro:
        # Nunca logamos headers/params completos: a chave da API está neles
        logger.warning('Falha ao consultar %s: %s', url.split('?')[0], type(erro).__name__)
        raise ErroApiExterna(str(erro)) from erro


# ---------------------------------------------------------------------------
# ViaCEP
# ---------------------------------------------------------------------------
def limpar_cep(cep):
    """Devolve só os 8 dígitos do CEP, ou None se o formato for inválido."""
    digitos = re.sub(r'\D', '', cep or '')
    return digitos if len(digitos) == 8 else None


def buscar_endereco_por_cep(cep):
    """
    Consulta o ViaCEP. Retorna um dict com logradouro/bairro/cidade/uf,
    ou None se o CEP não existe. Levanta ErroApiExterna se o serviço falhar.
    """
    digitos = limpar_cep(cep)
    if not digitos:
        return None

    chave = f'viacep:{digitos}'
    endereco = cache.get(chave)
    if endereco is not None:
        return endereco or None

    dados = _get_json(VIACEP_URL.format(cep=digitos))
    # CEP com formato válido mas inexistente volta {"erro": true}
    if not isinstance(dados, dict) or dados.get('erro'):
        cache.set(chave, {}, CACHE_CEP_SEGUNDOS)
        return None

    endereco = {
        'cep': dados.get('cep', ''),
        'logradouro': dados.get('logradouro', ''),
        'bairro': dados.get('bairro', ''),
        'cidade': dados.get('localidade', ''),
        'uf': dados.get('uf', ''),
    }
    cache.set(chave, endereco, CACHE_CEP_SEGUNDOS)
    return endereco


# ---------------------------------------------------------------------------
# TheDogAPI / TheCatAPI
# ---------------------------------------------------------------------------
# Tradução dos temperamentos mais comuns (as APIs respondem em inglês).
# O que não estiver aqui aparece no original, sem quebrar nada.
TRADUCAO_TEMPERAMENTO = {
    'active': 'ativo', 'adaptable': 'adaptável', 'adventurous': 'aventureiro',
    'affectionate': 'carinhoso', 'agile': 'ágil', 'alert': 'alerta',
    'aloof': 'reservado', 'amiable': 'amigável', 'athletic': 'atlético',
    'attentive': 'atento', 'bold': 'ousado', 'bossy': 'mandão',
    'bright': 'esperto', 'brave': 'corajoso', 'calm': 'calmo',
    'cautious': 'cauteloso', 'charming': 'encantador', 'cheerful': 'alegre',
    'clever': 'esperto', 'clownish': 'palhaço', 'companionable': 'companheiro',
    'confident': 'confiante', 'courageous': 'corajoso', 'cranky': 'rabugento',
    'curious': 'curioso', 'dependable': 'confiável', 'determined': 'determinado',
    'devoted': 'devotado', 'docile': 'dócil', 'dominant': 'dominante',
    'easygoing': 'tranquilo', 'eager': 'ansioso para agradar',
    'energetic': 'energético', 'even tempered': 'equilibrado',
    'extroverted': 'extrovertido', 'faithful': 'fiel', 'fearless': 'destemido',
    'fierce': 'feroz', 'friendly': 'amigável', 'fun-loving': 'brincalhão',
    'gentle': 'gentil', 'good-natured': 'bonzinho', 'happy': 'feliz',
    'hardworking': 'trabalhador', 'independent': 'independente',
    'intelligent': 'inteligente', 'intense': 'intenso', 'inquisitive': 'inquisitivo',
    'joyful': 'alegre', 'kind': 'gentil', 'lively': 'animado', 'loving': 'amoroso',
    'loyal': 'leal', 'mischievous': 'travesso', 'obedient': 'obediente',
    'observant': 'observador', 'outgoing': 'sociável', 'patient': 'paciente',
    'peaceful': 'pacífico', 'perceptive': 'perceptivo', 'playful': 'brincalhão',
    'powerful': 'forte', 'protective': 'protetor', 'quick': 'rápido',
    'quiet': 'quieto', 'receptive': 'receptivo', 'reserved': 'reservado',
    'responsive': 'atencioso', 'self-confidence': 'autoconfiante',
    'self-assured': 'autoconfiante', 'sensitive': 'sensível', 'sociable': 'sociável',
    'spirited': 'espirituoso', 'stable': 'estável', 'strong': 'forte',
    'stubborn': 'teimoso', 'sweet': 'doce', 'sweet-tempered': 'doce',
    'tenacious': 'tenaz', 'territorial': 'territorial', 'tolerant': 'tolerante',
    'trainable': 'treinável', 'trusting': 'confiante', 'warm': 'caloroso',
    'watchful': 'vigilante', 'willful': 'determinado', 'wild': 'selvagem',
    'yappy': 'latidor',
}


def traduzir_temperamento(texto):
    """'Kind, Outgoing, Even Tempered' -> 'gentil, sociável, equilibrado' (capitalizado)."""
    palavras = [p.strip() for p in (texto or '').split(',') if p.strip()]
    traduzidas = [TRADUCAO_TEMPERAMENTO.get(p.lower(), p.lower()) for p in palavras]
    resultado = ', '.join(traduzidas)
    return resultado[:1].upper() + resultado[1:]


def buscar_temperamento_raca(especie, raca):
    """
    Busca o temperamento da raça na TheDogAPI (cão) ou TheCatAPI (gato).
    Retorna o texto em português, ou None se a raça não foi encontrada.
    Levanta ErroApiExterna se o serviço falhar.
    """
    raca = (raca or '').strip()
    if especie == 'CAO':
        url, chave_api = THEDOGAPI_URL, settings.THEDOGAPI_KEY
    elif especie == 'GATO':
        url, chave_api = THECATAPI_URL, settings.THECATAPI_KEY
    else:
        return None
    if not raca:
        return None

    chave = f'raca:{especie}:{raca.lower()}'
    temperamento = cache.get(chave)
    if temperamento is not None:
        return temperamento or None

    headers = {'x-api-key': chave_api} if chave_api else {}
    resultados = _get_json(url, params={'q': raca}, headers=headers)

    temperamento = ''
    if isinstance(resultados, list):
        # Pega a primeira raça que tenha temperamento preenchido
        for item in resultados:
            if isinstance(item, dict) and item.get('temperament'):
                temperamento = traduzir_temperamento(item['temperament'])
                break
    cache.set(chave, temperamento, CACHE_RACA_SEGUNDOS)
    return temperamento or None


# ---------------------------------------------------------------------------
# Enriquecimento do cadastro do pet
# ---------------------------------------------------------------------------
class ResultadoEnriquecimento:
    OK = 'ok'
    SRD = 'srd'
    NAO_ENCONTRADA = 'nao_encontrada'
    INDISPONIVEL = 'indisponivel'
    NAO_APLICAVEL = 'nao_aplicavel'


def enriquecer_pet(pet):
    """
    Preenche pet.temperamento a partir da raça (não salva no banco).

    - SRD: não chama API nenhuma, usa a etiqueta padrão (poupa requisições).
    - Cão/gato de raça: consulta TheDogAPI/TheCatAPI.
    - Falha ou raça desconhecida: deixa o temperamento vazio e o cadastro
      segue normalmente com os dados informados pela ONG.
    Devolve um ResultadoEnriquecimento para a view avisar o usuário.
    """
    R = ResultadoEnriquecimento
    if pet.is_srd:
        pet.temperamento = TEMPERAMENTO_SRD
        return R.SRD
    if pet.especie not in ('CAO', 'GATO'):
        pet.temperamento = ''
        return R.NAO_APLICAVEL
    try:
        temperamento = buscar_temperamento_raca(pet.especie, pet.raca)
    except ErroApiExterna:
        pet.temperamento = ''
        return R.INDISPONIVEL
    if not temperamento:
        pet.temperamento = ''
        return R.NAO_ENCONTRADA
    pet.temperamento = temperamento
    return R.OK
