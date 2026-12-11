from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from adocoes.models import SolicitacaoAdocao
from pets.models import Pet

MSG_SUCESSO = 'Pedido submetido com sucesso! O abrigo entrará em contacto.'


class AnimalSerializer(serializers.ModelSerializer):
    """Campos do contrato (docs/api/contrato-api.md, seção 2.1) + alguns extras úteis."""

    especie = serializers.CharField(source='get_especie_display', read_only=True)
    porte = serializers.CharField(source='get_porte_display', read_only=True)
    status_disponivel = serializers.SerializerMethodField()
    abrigo_id = serializers.IntegerField(source='ong_id', read_only=True)
    abrigo_nome = serializers.CharField(source='ong.nome', read_only=True)
    cidade = serializers.CharField(source='ong.cidade', read_only=True)
    uf = serializers.CharField(source='ong.uf', read_only=True)
    foto = serializers.SerializerMethodField()

    class Meta:
        model = Pet
        fields = [
            'id', 'nome', 'especie', 'raca', 'porte', 'temperamento',
            'status_disponivel', 'abrigo_id',
            'abrigo_nome', 'cidade', 'uf', 'idade_meses', 'vacina_em_dia',
            'castrado', 'descricao', 'status', 'foto',
        ]
        read_only_fields = fields

    def get_status_disponivel(self, pet) -> bool:
        # "Disponível" = ainda pode receber pedidos (não foi adotado)
        return pet.status != Pet.Status.ADOTADO

    def get_foto(self, pet) -> str:
        url = pet.foto_url
        request = self.context.get('request')
        return request.build_absolute_uri(url) if request else url


class PedidoAdocaoCreateSerializer(serializers.Serializer):
    """Corpo do POST /api/v1/pedidos-adocao/ (contrato, seção 2.2)."""

    animal_id = serializers.PrimaryKeyRelatedField(
        queryset=Pet.objects.filter(ativo=True), source='pet', label='ID do animal',
        error_messages={'does_not_exist': 'Animal não encontrado.'},
    )
    mensagem = serializers.CharField(max_length=1000, help_text='Por que você quer adotar este animal?')
    # Opcionais: o pedido já vai em nome do usuário autenticado. Se informados,
    # entram no início da mensagem para a ONG saber como falar com a pessoa.
    nome_adotante = serializers.CharField(max_length=150, required=False, allow_blank=True)
    contacto_adotante = serializers.CharField(max_length=150, required=False, allow_blank=True)

    def validate(self, attrs):
        usuario = self.context['request'].user
        partes = [attrs.get('nome_adotante', '').strip(), attrs.get('contacto_adotante', '').strip()]
        contato = ' — '.join(p for p in partes if p)
        texto = attrs['mensagem']
        if contato:
            texto = f'[Contato informado: {contato}]\n{texto}'

        solicitacao = SolicitacaoAdocao(adotante=usuario, pet=attrs['pet'], mensagem_interesse=texto)
        # Reaproveita as regras do model: pet indisponível, pedido pendente duplicado etc.
        try:
            solicitacao.full_clean()
        except DjangoValidationError as erro:
            mensagens = erro.message_dict if hasattr(erro, 'error_dict') else {'detail': erro.messages}
            raise serializers.ValidationError(mensagens) from erro
        return {'solicitacao': solicitacao}

    def create(self, validated_data):
        solicitacao = validated_data['solicitacao']
        solicitacao.save()
        return solicitacao


class PedidoCriadoSerializer(serializers.Serializer):
    """Resposta 201 do contrato."""

    id = serializers.IntegerField()
    mensagem_sucesso = serializers.CharField()
    data_pedido = serializers.DateTimeField()


class PedidoAdocaoSerializer(serializers.ModelSerializer):
    """Leitura dos pedidos do usuário (adotante: os enviados; ONG: os recebidos)."""

    animal_id = serializers.IntegerField(source='pet_id', read_only=True)
    animal_nome = serializers.CharField(source='pet.nome', read_only=True)
    status = serializers.CharField(source='get_status_pedido_display', read_only=True)
    mensagem = serializers.CharField(source='mensagem_interesse', read_only=True)
    data_pedido = serializers.DateTimeField(source='data_solicitacao', read_only=True)
    observacao = serializers.CharField(source='observacao_ong', read_only=True)

    class Meta:
        model = SolicitacaoAdocao
        fields = ['id', 'animal_id', 'animal_nome', 'status', 'mensagem', 'data_pedido', 'observacao']
        read_only_fields = fields
