from django.db.models import Q
from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from adocoes.models import SolicitacaoAdocao
from pets.models import Pet

from .filters import PetFilter
from .permissions import IsAdotante
from .serializers import (
    MSG_SUCESSO,
    AnimalSerializer,
    PedidoAdocaoCreateSerializer,
    PedidoAdocaoSerializer,
    PedidoCriadoSerializer,
)


@extend_schema_view(
    list=extend_schema(summary='Listar animais', tags=['Animais']),
    retrieve=extend_schema(summary='Detalhar um animal', tags=['Animais']),
)
class AnimalViewSet(viewsets.ReadOnlyModelViewSet):
    """Consulta pública (sem login) dos animais cadastrados e ativos na plataforma."""

    serializer_class = AnimalSerializer
    permission_classes = [AllowAny]  # leitura pública
    filterset_class = PetFilter  # busca e ordenação vêm dos backends padrão do settings
    search_fields = ['nome', 'raca']
    ordering_fields = ['criado_em', 'nome', 'idade_meses']
    ordering = ['-criado_em']

    def get_queryset(self):
        return Pet.objects.filter(ativo=True).select_related('ong')


@extend_schema_view(
    list=extend_schema(summary='Listar meus pedidos', tags=['Pedidos de adoção']),
    retrieve=extend_schema(summary='Detalhar um pedido', tags=['Pedidos de adoção']),
    create=extend_schema(
        summary='Submeter pedido de adoção',
        description='Requer token JWT de uma conta **Adotante** (`POST /api/v1/auth/token/`).',
        tags=['Pedidos de adoção'],
        request=PedidoAdocaoCreateSerializer,
        responses={201: PedidoCriadoSerializer},
        examples=[
            OpenApiExample(
                'Pedido',
                request_only=True,
                value={
                    'animal_id': 1,
                    'nome_adotante': 'Ana Ferreira',
                    'contacto_adotante': 'ana.ferreira@email.com',
                    'mensagem': 'Gostaria de agendar uma visita para conhecer o Max.',
                },
            ),
        ],
    ),
)
class PedidoAdocaoViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    filter_backends = []
    pagination_class = None

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsAdotante()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'create':
            return PedidoAdocaoCreateSerializer
        return PedidoAdocaoSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):  # geração do schema (sem usuário)
            return SolicitacaoAdocao.objects.none()
        usuario = self.request.user
        # Adotante vê os próprios pedidos; ONG vê os recebidos nos seus pets
        return (
            SolicitacaoAdocao.objects.filter(Q(adotante=usuario) | Q(pet__ong=usuario))
            .select_related('pet')
            .order_by('-data_solicitacao')
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        solicitacao = serializer.save()
        corpo = PedidoCriadoSerializer({
            'id': solicitacao.pk,
            'mensagem_sucesso': MSG_SUCESSO,
            'data_pedido': solicitacao.data_solicitacao,
        }).data
        return Response(corpo, status=status.HTTP_201_CREATED)
