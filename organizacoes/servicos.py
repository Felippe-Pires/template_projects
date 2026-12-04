import re

import requests


class CepError(Exception):
    pass


def consultar_cep(cep):
    cep = re.sub(r"\D", "", cep or "")
    if len(cep) != 8:
        raise CepError("CEP inválido. Digite 8 números.")

    try:
        resposta = requests.get(f"https://viacep.com.br/ws/{cep}/json/", timeout=5)
        resposta.raise_for_status()
        dados = resposta.json()
    except requests.Timeout:
        raise CepError("O serviço de CEP demorou para responder. Tente de novo.")
    except ValueError:
        raise CepError("Resposta inválida do serviço de CEP.")
    except requests.RequestException:
        raise CepError("Não foi possível consultar o CEP agora.")

    if not isinstance(dados, dict) or dados.get("erro"):
        raise CepError("CEP não encontrado.")

    return {
        "cep": cep,
        "rua": dados.get("logradouro", ""),
        "bairro": dados.get("bairro", ""),
        "cidade": dados.get("localidade", ""),
        "estado": dados.get("uf", ""),
    }