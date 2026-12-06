from rest_framework import serializers

from animais.models import Animal
from animais.views import animais_permitidos
from organizacoes.models import Organizacao
from petcare.models import RegistroSaude


class OrganizacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organizacao
        fields = [
            "id", "nome", "cnpj", "email", "telefone",
            "cep", "rua", "bairro", "cidade", "estado", "criado_em",
        ]
        read_only_fields = ["criado_em"]


class AnimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = [
            "id", "organizacao", "nome", "especie", "raca",
            "idade_meses", "situacao", "criado_em","sexo", "porte", "observacoes",
        ]
        read_only_fields = ["criado_em"]
        extra_kwargs = {"organizacao": {"required": False}}


class RegistroSaudeSerializer(serializers.ModelSerializer):
    animal_nome = serializers.CharField(source="animal.nome", read_only=True)

    class Meta:
        model = RegistroSaude
        fields = [
            "id", "animal", "animal_nome", "tipo", "descricao", "data",
            "data_retorno", "responsavel", "status", "observacoes", "criado_em",
        ]
        read_only_fields = ["criado_em"]

    def validate_animal(self, animal):
        request = self.context["request"]
        if not animais_permitidos(request.user).filter(pk=animal.pk).exists():
            raise serializers.ValidationError("Animal não encontrado.")
        return animal

    def validate(self, dados):
        data = dados.get("data")
        retorno = dados.get("data_retorno")
        if data and retorno and retorno < data:
            raise serializers.ValidationError(
                {"data_retorno": "O retorno não pode ser antes da data do registro."}
            )
        return dados