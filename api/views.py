from rest_framework import permissions, viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from animais.views import animais_permitidos
from organizacoes.models import Organizacao
from organizacoes.servicos import CepError, consultar_cep
from petcare.views import registros_permitidos

from .serializers import (
    AnimalSerializer,
    OrganizacaoSerializer,
    RegistroSaudeSerializer,
)


def perfil_de(user):
    return getattr(user, "perfil", None)


class SomenteAdminEscreve(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        perfil = perfil_de(request.user)
        return perfil is not None and perfil.tipo == "admin"


class OrganizacaoViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizacaoSerializer
    permission_classes = [SomenteAdminEscreve]
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        perfil = perfil_de(self.request.user)
        if perfil is None:
            return Organizacao.objects.none()
        qs = Organizacao.objects.all().order_by("nome")
        if perfil.tipo == "admin":
            return qs
        return qs.filter(pk=perfil.organizacao_id)


class AnimalViewSet(viewsets.ModelViewSet):
    serializer_class = AnimalSerializer

    def get_queryset(self):
        qs = animais_permitidos(self.request.user).order_by("nome")
        especie = self.request.query_params.get("especie")
        situacao = self.request.query_params.get("situacao")
        if especie:
            qs = qs.filter(especie=especie)
        if situacao:
            qs = qs.filter(situacao=situacao)
        return qs

    def perform_create(self, serializer):
        perfil = perfil_de(self.request.user)
        if perfil is None:
            raise PermissionDenied("Usuário sem perfil.")
        if perfil.tipo == "admin":
            if not serializer.validated_data.get("organizacao"):
                raise ValidationError({"organizacao": "Obrigatório para administrador."})
            serializer.save()
        else:
            if perfil.organizacao is None:
                raise PermissionDenied("Usuário sem organização.")
            serializer.save(organizacao=perfil.organizacao)

    def perform_update(self, serializer):
        perfil = perfil_de(self.request.user)
        if perfil is not None and perfil.tipo == "admin":
            serializer.save()
        else:
            serializer.save(organizacao=perfil.organizacao)


class RegistroSaudeViewSet(viewsets.ModelViewSet):
    serializer_class = RegistroSaudeSerializer

    def get_queryset(self):
        qs = registros_permitidos(self.request.user).order_by("-data", "-id")
        tipo = self.request.query_params.get("tipo")
        animal = self.request.query_params.get("animal")
        if tipo:
            qs = qs.filter(tipo=tipo)
        if animal:
            qs = qs.filter(animal_id=animal)
        return qs


@api_view(["GET"])
def buscar_cep(request, cep):
    try:
        dados = consultar_cep(cep)
    except CepError as erro:
        return Response({"erro": str(erro)}, status=400)
    return Response(dados)