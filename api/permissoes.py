from ajudapet.models import Doador, Produto
from animais.views import animais_permitidos
from lar_temporario.models import Acolhedor
from voluntpet.models import Voluntario


def perfil_de(user):
    return getattr(user, "perfil", None)


def filtrar_por_org(qs, user, campo="organizacao"):
    perfil = perfil_de(user)
    if perfil is None:
        return qs.none()
    if perfil.tipo == "admin":
        return qs
    if perfil.organizacao_id is None:
        return qs.none()
    return qs.filter(**{campo: perfil.organizacao_id})


def animais_do_usuario(user):
    return animais_permitidos(user)


def produtos_do_usuario(user):
    return filtrar_por_org(Produto.objects.all(), user)


def doadores_do_usuario(user):
    return filtrar_por_org(Doador.objects.all(), user)


def acolhedores_do_usuario(user):
    return filtrar_por_org(Acolhedor.objects.all(), user)


def voluntarios_do_usuario(user):
    return filtrar_por_org(Voluntario.objects.all(), user)