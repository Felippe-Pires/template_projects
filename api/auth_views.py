from datetime import date, timedelta

from django.contrib.auth import authenticate, get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from animais.views import animais_permitidos
from petcare.views import registros_permitidos


def dados_usuario(user):
    perfil = getattr(user, "perfil", None)
    org = perfil.organizacao if perfil else None
    return {
        "id": user.id,
        "nome": user.get_full_name() or user.username,
        "email": user.email,
        "tipo": perfil.tipo if perfil else None,
        "organizacao": {"id": org.id, "nome": org.nome} if org else None,
    }


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    email = (request.data.get("email") or "").strip()
    senha = request.data.get("password") or request.data.get("senha") or ""
    User = get_user_model()
    usuario = User.objects.filter(email__iexact=email).first() if email else None
    username = usuario.username if usuario else email
    user = authenticate(request, username=username, password=senha)
    if user is None or not user.is_active:
        return Response({"detail": "E-mail ou senha incorretos."}, status=401)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"access": token.key, "usuario": dados_usuario(user)})


@api_view(["POST"])
def logout(request):
    Token.objects.filter(user=request.user).delete()
    return Response(status=204)


@api_view(["GET"])
def me(request):
    return Response(dados_usuario(request.user))


@api_view(["GET"])
def resumo(request):
    hoje = date.today()
    animais = animais_permitidos(request.user)
    registros = registros_permitidos(request.user)
    return Response({
        "animais_total": animais.count(),
        "abrigados": animais.filter(situacao="abrigado").count(),
        "em_lar_temporario": animais.filter(situacao="lar_temporario").count(),
        "adotados": animais.filter(situacao="adotado").count(),
        "cuidados_pendentes": registros.filter(data_retorno__lte=hoje + timedelta(days=7)).count(),
        "retornos_vencidos": registros.filter(data_retorno__lt=hoje).count(),
    })