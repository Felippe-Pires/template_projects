from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from adocoes.models import SolicitacaoAdocao
from pataamiga.integracoes import ResultadoEnriquecimento as Enriquecimento
from pataamiga.integracoes import enriquecer_pet
from usuarios.mixins import OngRequiredMixin

from .forms import PetFiltroForm, PetForm
from .models import Pet

PENDENTE = SolicitacaoAdocao.StatusPedido.PENDENTE


class EnriquecerPetMixin:
    """
    Antes de salvar, preenche o temperamento pela API externa (TheDog/TheCatAPI).
    Só consulta quando é cadastro novo, quando a raça/espécie mudou ou quando o
    temperamento ainda está vazio. Se a API falhar, o pet é salvo do mesmo jeito.
    """

    def form_valid(self, form):
        pet = form.instance
        precisa = (
            pet._state.adding
            or not pet.temperamento
            or {'raca', 'especie'} & set(form.changed_data)
        )
        if precisa:
            resultado = enriquecer_pet(pet)
            if resultado == Enriquecimento.INDISPONIVEL:
                messages.warning(
                    self.request,
                    'O serviço de informações de raça está fora do ar agora. '
                    'O pet foi salvo só com os dados que você preencheu.',
                )
            elif resultado == Enriquecimento.NAO_ENCONTRADA:
                messages.info(self.request, f'Não encontramos informações de temperamento para "{pet.raca}".')
        return super().form_valid(form)


class PetListView(ListView):
    """Busca pública de pets, com filtros combinados e paginação."""

    template_name = 'pets/pet_list.html'
    context_object_name = 'pets'
    paginate_by = 9

    def get_queryset(self):
        pets = Pet.objects.filter(ativo=True).select_related('ong')
        self.filtro = PetFiltroForm(self.request.GET or None)
        if self.filtro.is_valid():
            return self.filtro.filtrar(pets)
        # Sem filtros (ou com filtro inválido): mostra quem ainda pode ser adotado
        return pets.exclude(status=Pet.Status.ADOTADO)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filtro'] = self.filtro
        return context


class PetDetailView(DetailView):
    template_name = 'pets/pet_detail.html'
    context_object_name = 'pet'

    def get_queryset(self):
        pets = Pet.objects.select_related('ong')
        usuario = self.request.user
        # Pet inativo só aparece para a própria ONG
        if usuario.is_authenticated and usuario.is_ong:
            return pets.filter(Q(ativo=True) | Q(ong=usuario))
        return pets.filter(ativo=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pet = self.object
        usuario = self.request.user

        context['eh_dono'] = usuario.is_authenticated and pet.ong_id == usuario.pk
        if context['eh_dono']:
            context['solicitacoes'] = pet.solicitacoes.select_related('adotante')
        if usuario.is_authenticated and usuario.is_adotante:
            # Último pedido deste adotante para este pet (se tiver)
            context['minha_solicitacao'] = pet.solicitacoes.filter(adotante=usuario).first()
        return context


class PetCreateView(OngRequiredMixin, EnriquecerPetMixin, CreateView):
    form_class = PetForm
    template_name = 'pets/pet_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # A ONG dona é sempre quem está logado, nunca um campo do formulário
        kwargs['instance'] = Pet(ong=self.request.user)
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, f'{form.instance.nome} já está na vitrine!')
        return super().form_valid(form)


class PetUpdateView(OngRequiredMixin, EnriquecerPetMixin, UpdateView):
    form_class = PetForm
    template_name = 'pets/pet_form.html'

    def get_queryset(self):
        # A ONG só edita os próprios pets (pet de outra ONG dá 404)
        return Pet.objects.filter(ong=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Dados do pet atualizados.')
        return super().form_valid(form)


class PetInativarView(OngRequiredMixin, DetailView):
    """Exclusão lógica: o GET mostra a confirmação e o POST tira o pet da vitrine."""

    template_name = 'pets/pet_confirmar_inativar.html'
    context_object_name = 'pet'

    def get_queryset(self):
        return Pet.objects.filter(ong=self.request.user, ativo=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pendentes'] = self.object.solicitacoes.filter(status_pedido=PENDENTE).count()
        return context

    def post(self, request, *args, **kwargs):
        pet = self.get_object()
        recusados = pet.inativar()
        mensagem = f'{pet.nome} saiu da vitrine. Você pode reativar quando quiser.'
        if recusados:
            mensagem += f' Pedidos pendentes recusados: {recusados}.'
        messages.success(request, mensagem)
        return redirect('pets:meus_pets')


class PetReativarView(OngRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        pet = get_object_or_404(Pet, pk=pk, ong=request.user, ativo=False)
        pet.ativo = True
        pet.save(update_fields=['ativo'])
        messages.success(request, f'{pet.nome} voltou para a vitrine.')
        return redirect('pets:meus_pets')


class MeusPetsView(OngRequiredMixin, ListView):
    template_name = 'pets/meus_pets.html'
    context_object_name = 'pets'
    paginate_by = 12

    def get_queryset(self):
        return (
            Pet.objects.filter(ong=self.request.user)
            .annotate(pendentes=Count('solicitacoes', filter=Q(solicitacoes__status_pedido=PENDENTE)))
            .order_by('-ativo', '-criado_em')
        )
