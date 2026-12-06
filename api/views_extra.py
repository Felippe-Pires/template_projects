from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError

from ajudapet.models import Doador, Movimentacao, Produto
from lar_temporario.models import Acolhedor, Acolhimento
from voluntpet.models import Tarefa, Voluntario

from .permissoes import filtrar_por_org, perfil_de
from .serializers_extra import (
    AcolhedorSerializer,
    AcolhimentoSerializer,
    DoacaoSerializer,
    DoadorSerializer,
    MovimentacaoSerializer,
    ProdutoSerializer,
    TarefaSerializer,
    VoluntarioSerializer,
)


class BaseViewSet(viewsets.ModelViewSet):
    modelo = None
    campo_org = "organizacao"
    tem_organizacao = True
    ordenacao = ("-id",)
    relacionados = ()
    filtros_texto = ()
    filtros_id = ()

    def get_queryset(self):
        qs = self.modelo.objects.all()
        if self.relacionados:
            qs = qs.select_related(*self.relacionados)
        qs = filtrar_por_org(qs, self.request.user, self.campo_org)
        params = self.request.query_params
        for nome in self.filtros_texto:
            valor = params.get(nome)
            if valor:
                qs = qs.filter(**{nome: valor})
        for nome in self.filtros_id:
            valor = params.get(nome)
            if valor and valor.isdigit():
                qs = qs.filter(**{nome: int(valor)})
        return qs.order_by(*self.ordenacao)

    def perfil(self):
        perfil = perfil_de(self.request.user)
        if perfil is None:
            raise PermissionDenied("Usuário sem perfil.")
        return perfil

    def extras(self):
        return {}

    def depois_de_salvar(self, instancia):
        pass

    def perform_create(self, serializer):
        extras = self.extras()
        if self.tem_organizacao:
            perfil = self.perfil()
            if perfil.tipo == "admin":
                if not serializer.validated_data.get("organizacao"):
                    raise ValidationError({"organizacao": "Obrigatório para administrador."})
            elif perfil.organizacao is None:
                raise PermissionDenied("Usuário sem organização.")
            else:
                extras["organizacao"] = perfil.organizacao
        instancia = serializer.save(**extras)
        self.depois_de_salvar(instancia)

    def perform_update(self, serializer):
        extras = {}
        if self.tem_organizacao:
            perfil = self.perfil()
            if perfil.tipo != "admin":
                extras["organizacao"] = perfil.organizacao
        instancia = serializer.save(**extras)
        self.depois_de_salvar(instancia)


class DoadorViewSet(BaseViewSet):
    modelo = Doador
    serializer_class = DoadorSerializer
    ordenacao = ("nome",)


class EstoqueViewSet(BaseViewSet):
    modelo = Produto
    serializer_class = ProdutoSerializer
    ordenacao = ("nome",)

    def perform_create(self, serializer):
        self._qtd = serializer.validated_data.pop("quantidade", None)
        super().perform_create(serializer)

    def perform_update(self, serializer):
        self._qtd = serializer.validated_data.pop("quantidade", None)
        super().perform_update(serializer)

    def depois_de_salvar(self, produto):
        qtd = getattr(self, "_qtd", None)
        if qtd is None:
            return
        diferenca = qtd - produto.saldo()
        if diferenca:
            Movimentacao.objects.create(
                produto=produto,
                tipo="entrada" if diferenca > 0 else "saida",
                quantidade=abs(diferenca),
                observacao="Ajuste de estoque",
            )


class MovimentacaoViewSet(BaseViewSet):
    modelo = Movimentacao
    serializer_class = MovimentacaoSerializer
    campo_org = "produto__organizacao"
    tem_organizacao = False
    relacionados = ("produto", "doador")
    ordenacao = ("-data", "-id")
    filtros_texto = ("tipo",)
    filtros_id = ("produto",)
    http_method_names = ["get", "post", "head", "options"]


class DoacaoViewSet(MovimentacaoViewSet):
    serializer_class = DoacaoSerializer
    http_method_names = ["get", "post", "put", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return (
            super().get_queryset()
            .filter(tipo="entrada")
            .exclude(observacao="Ajuste de estoque")
        )

    def extras(self):
        return {"tipo": "entrada"}

    def perform_create(self, serializer):
        dados = serializer.validated_data
        nome = (dados.pop("produto_nome_novo", "") or dados.get("descricao") or "").strip()
        unidade = dados.pop("unidade", "un")
        if not dados.get("produto"):
            perfil = self.perfil()
            if perfil.organizacao is None:
                raise ValidationError({"produto": "Escolha um produto (administrador sem organização)."})
            produto, _ = Produto.objects.get_or_create(
                organizacao=perfil.organizacao, nome=nome, defaults={"unidade": unidade}
            )
            if produto.unidade != unidade:
                produto.unidade = unidade
                produto.save(update_fields=["unidade"])
            dados["produto"] = produto
        serializer.save(**self.extras())

    def perform_update(self, serializer):
        serializer.validated_data.pop("produto_nome_novo", None)
        serializer.validated_data.pop("unidade", None)
        serializer.save()

    def handle_exception(self, exc):
        resposta = super().handle_exception(exc)
        if resposta.status_code == 400:
            print("ERRO 400 DOACAO:", resposta.data)
        return resposta


class VoluntarioViewSet(BaseViewSet):
    modelo = Voluntario
    serializer_class = VoluntarioSerializer
    ordenacao = ("nome",)


class TarefaViewSet(BaseViewSet):
    modelo = Tarefa
    serializer_class = TarefaSerializer
    relacionados = ("voluntario", "animal")
    filtros_texto = ("status",)
    filtros_id = ("voluntario", "animal")


class AcolhedorViewSet(BaseViewSet):
    modelo = Acolhedor
    serializer_class = AcolhedorSerializer
    ordenacao = ("nome",)


class AcolhimentoViewSet(BaseViewSet):
    modelo = Acolhimento
    serializer_class = AcolhimentoSerializer
    campo_org = "animal__organizacao"
    tem_organizacao = False
    relacionados = ("animal", "acolhedor")
    ordenacao = ("-data_inicio", "-id")
    filtros_texto = ("situacao",)
    filtros_id = ("animal", "acolhedor")

    def depois_de_salvar(self, instancia):
        animal = instancia.animal
        if instancia.situacao == "ativo":
            animal.situacao = "lar_temporario"
        elif animal.situacao == "lar_temporario":
            animal.situacao = "abrigado"
        animal.save(update_fields=["situacao"])

    def perform_destroy(self, instance):
        animal = instance.animal
        estava_ativo = instance.situacao == "ativo"
        instance.delete()
        if estava_ativo and animal.situacao == "lar_temporario":
            animal.situacao = "abrigado"
            animal.save(update_fields=["situacao"])