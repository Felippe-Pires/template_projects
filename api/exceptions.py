from rest_framework.views import exception_handler


def handler_com_log(exc, context):
    resposta = exception_handler(exc, context)
    if resposta is not None and resposta.status_code == 400:
        print("ERRO 400:", context["request"].path, resposta.data)
    return resposta