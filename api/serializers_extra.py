from datetime import date

from rest_framework import serializers

from ajudapet.models import Doador, Movimentacao, Produto
from lar_temporario.models import Acolhedor, Acolhimento
from voluntpet.models import Tarefa, Voluntario

from .permissoes import (
    acolhedores_do_usuario,
    animais_do_usuario,
    doadores_do_usuario,
    produtos_do_usuario,
    voluntarios_do_usuario,
)

ORG_OPCIONAL = {"organizacao": {"required": False}}


def validar_pertence(queryset, objeto, nome):
    if objeto is not None and not queryset.filter(pk=objeto.pk).exists():
        raise serializers.ValidationError(f"{nome} não encontrado.")


class DoadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doador
        fields = ["id", "organizacao", "nome", "telefone", "email", "criado_em"]
        read_only_fields = ["criado_em"]
        extra_kwargs = ORG_OPCIONAL


class ProdutoSerializer(serializers.ModelSerializer):
    saldo = serializers.SerializerMethodField()
    estoque_baixo = serializers.SerializerMethodField()
    quantidade = serializers.IntegerField(write_only=True, required=False, min_value=0)

    class Meta:
        model = Produto
        fields = [
            "id", "organizacao", "nome", "unidade", "estoque_minimo",
            "categoria", "observacoes", "quantidade", "saldo", "estoque_baixo",
        ]
        extra_kwargs = ORG_OPCIONAL

    def get_saldo(self, obj) -> int:
        return obj.saldo()

    def get_estoque_baixo(self, obj) -> bool:
        return obj.saldo() <= obj.estoque_minimo

class MovimentacaoSerializer(serializers.ModelSerializer):
    produto_nome = serializers.CharField(source="produto.nome", read_only=True)
    produto_unidade = serializers.CharField(source="produto.unidade", read_only=True)
    doador_cadastro = serializers.CharField(source="doador.nome", read_only=True, allow_null=True)

    class Meta:
        model = Movimentacao
        fields = [
            "id", "produto", "produto_nome", "produto_unidade", "tipo", "quantidade",
            "data", "doador", "doador_nome", "doador_cadastro", "observacao",
            "tipo_doacao", "descricao", "status", "criado_em",
        ]
        read_only_fields = ["criado_em"]

    def validate(self, dados):
        request = self.context["request"]
        produto = dados.get("produto")
        doador = dados.get("doador")
        validar_pertence(produtos_do_usuario(request.user), produto, "Produto")
        validar_pertence(doadores_do_usuario(request.user), doador, "Doador")
        if doador and produto and doador.organizacao_id != produto.organizacao_id:
            raise serializers.ValidationError({"doador": "Esse doador é de outra organização."})
        tipo = dados.get("tipo", "entrada")
        quantidade = dados.get("quantidade", 0)
        if tipo == "saida" and produto and quantidade > produto.saldo():
            raise serializers.ValidationError(
                {"quantidade": f"Estoque insuficiente. Saldo atual: {produto.saldo()}."}
            )
        return dados


class DoacaoSerializer(MovimentacaoSerializer):
    produto = serializers.PrimaryKeyRelatedField(queryset=Produto.objects.all(), required=False)
    produto_nome_novo = serializers.CharField(write_only=True, required=False, allow_blank=True)
    unidade = serializers.ChoiceField(choices=Produto.UNIDADES, write_only=True, required=False)

    class Meta(MovimentacaoSerializer.Meta):
        fields = MovimentacaoSerializer.Meta.fields + ["produto_nome_novo", "unidade"]
        read_only_fields = ["tipo", "criado_em"]

    def validate(self, dados):
        if not self.instance and not dados.get("produto"):
            if not (dados.get("produto_nome_novo") or dados.get("descricao")):
                raise serializers.ValidationError({"descricao": "Informe o item doado."})
        return super().validate(dados)

class AcolhedorSerializer(serializers.ModelSerializer):
    vagas_disponiveis = serializers.SerializerMethodField()

    class Meta:
        model = Acolhedor
        fields = [
            "id", "organizacao", "nome", "telefone", "email", "cep", "rua",
            "bairro", "cidade", "estado", "endereco", "tipo_animais", "observacoes",
            "capacidade", "ativo", "vagas_disponiveis", "criado_em",
        ]
        read_only_fields = ["criado_em"]
        extra_kwargs = ORG_OPCIONAL

    def get_vagas_disponiveis(self, obj) -> int:
        return obj.capacidade - obj.acolhimentos.filter(situacao="ativo").count()


class AcolhimentoSerializer(serializers.ModelSerializer):
    animal_nome = serializers.CharField(source="animal.nome", read_only=True)
    acolhedor_nome = serializers.CharField(source="acolhedor.nome", read_only=True)

    class Meta:
        model = Acolhimento
        fields = [
            "id", "animal", "animal_nome", "acolhedor", "acolhedor_nome",
            "data_inicio", "data_prevista_fim", "data_fim", "situacao",
            "observacoes", "criado_em",
        ]
        read_only_fields = ["criado_em"]

    def validate(self, dados):
        request = self.context["request"]
        inst = self.instance
        animal = dados.get("animal", getattr(inst, "animal", None))
        acolhedor = dados.get("acolhedor", getattr(inst, "acolhedor", None))
        situacao = dados.get("situacao", getattr(inst, "situacao", "ativo"))
        inicio = dados.get("data_inicio", getattr(inst, "data_inicio", None))
        fim = dados.get("data_fim", getattr(inst, "data_fim", None))

        validar_pertence(animais_do_usuario(request.user), animal, "Animal")
        validar_pertence(acolhedores_do_usuario(request.user), acolhedor, "Acolhedor")
        if animal and acolhedor and animal.organizacao_id != acolhedor.organizacao_id:
            raise serializers.ValidationError("Animal e acolhedor são de organizações diferentes.")
        if inicio and fim and fim < inicio:
            raise serializers.ValidationError({"data_fim": "A data final não pode ser antes do início."})

        if situacao == "ativo" and animal and acolhedor:
            ativos = Acolhimento.objects.filter(situacao="ativo")
            if inst:
                ativos = ativos.exclude(pk=inst.pk)
            if ativos.filter(animal=animal).exists():
                raise serializers.ValidationError({"animal": "Esse animal já está em um lar temporário."})
            if ativos.filter(acolhedor=acolhedor).count() >= acolhedor.capacidade:
                raise serializers.ValidationError({"acolhedor": "Esse acolhedor não tem vagas disponíveis."})

        if situacao == "encerrado" and not fim:
            dados["data_fim"] = date.today()
        return dados


class VoluntarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Voluntario
        fields = ["id", "organizacao", "nome", "telefone", "email", "disponibilidade","area","habilidades","periodo","observacoes", "ativo", "criado_em"]
        read_only_fields = ["criado_em"]
        extra_kwargs = ORG_OPCIONAL


class TarefaSerializer(serializers.ModelSerializer):
    voluntario_nome = serializers.CharField(source="voluntario.nome", read_only=True, allow_null=True)
    animal_nome = serializers.CharField(source="animal.nome", read_only=True, allow_null=True)

    class Meta:
        model = Tarefa
        fields = [
            "id", "organizacao", "voluntario", "voluntario_nome", "animal",
            "animal_nome", "titulo", "descricao", "data", "status", "criado_em",
        ]
        read_only_fields = ["criado_em"]
        extra_kwargs = ORG_OPCIONAL

    def validate(self, dados):
        request = self.context["request"]
        validar_pertence(voluntarios_do_usuario(request.user), dados.get("voluntario"), "Voluntário")
        validar_pertence(animais_do_usuario(request.user), dados.get("animal"), "Animal")
        return dados