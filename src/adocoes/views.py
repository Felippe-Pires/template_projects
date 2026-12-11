import csv

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.utils.functional import cached_property
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from pets.models import Pet
from usuarios.mixins import AdotanteRequiredMixin, OngRequiredMixin

from .forms import RelatorioFiltroForm, RespostaForm, SolicitacaoForm
from .models import SolicitacaoAdocao

Status = SolicitacaoAdocao.StatusPedido


# ---------------------------------------------------------------------------
# Adotante
# ---------------------------------------------------------------------------
class SolicitarAdocaoView(AdotanteRequiredMixin, CreateView):
    form_class = SolicitacaoForm
    template_name = 'adocoes/solicitacao_form.html'

    @cached_property
    def pet(self):
        return get_object_or_404(Pet.objects.select_related('ong'), pk=self.kwargs['pet_pk'], ativo=True)

    def get(self, request, *args, **kwargs):
        # Evita que o adotante preencha o formulário à toa
        pendente = self.pet.solicitacoes.filter(adotante=request.user, status_pedido=Status.PENDENTE).first()
        if pendente:
            messages.info(request, 'Você já tem uma solicitação pendente para este pet.')
            return redirect(pendente)
        if not self.pet.pode_receber_solicitacao:
            messages.warning(request, f'{self.pet.nome} já foi adotado(a).')
            return redirect(self.pet)
        return super().get(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Quem pede é sempre o usuário logado; o pet vem da URL
        kwargs['instance'] = SolicitacaoAdocao(adotante=self.request.user, pet=self.pet)
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pet'] = self.pet
        return context

    def form_valid(self, form):
        messages.success(self.request, f'Solicitação enviada! A ONG {self.pet.ong.nome} vai analisar seu pedido.')
        return super().form_valid(form)


class MinhasSolicitacoesView(AdotanteRequiredMixin, ListView):
    template_name = 'adocoes/minhas_solicitacoes.html'
    context_object_name = 'solicitacoes'
    paginate_by = 10

    def get_queryset(self):
        return SolicitacaoAdocao.objects.filter(adotante=self.request.user).select_related('pet', 'pet__ong')


class CancelarSolicitacaoView(AdotanteRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        solicitacao = get_object_or_404(SolicitacaoAdocao, pk=pk, adotante=request.user)
        try:
            solicitacao.cancelar()
        except ValidationError as erro:
            messages.error(request, ' '.join(erro.messages))
            return redirect(solicitacao)
        messages.info(request, 'Solicitação cancelada.')
        return redirect('adocoes:minhas')


# ---------------------------------------------------------------------------
# ONG
# ---------------------------------------------------------------------------
class SolicitacoesRecebidasView(OngRequiredMixin, ListView):
    template_name = 'adocoes/solicitacoes_recebidas.html'
    context_object_name = 'solicitacoes'
    paginate_by = 10

    def get_queryset(self):
        self.recebidas = SolicitacaoAdocao.objects.filter(pet__ong=self.request.user)
        # Por padrão abre nas pendentes, que são as que pedem ação da ONG
        self.status_atual = self.request.GET.get('status', Status.PENDENTE)
        solicitacoes = self.recebidas.select_related('pet', 'adotante')
        if self.status_atual in Status.values:
            return solicitacoes.filter(status_pedido=self.status_atual)
        self.status_atual = 'todas'
        return solicitacoes

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        contagem = dict(
            self.recebidas.order_by().values_list('status_pedido').annotate(total=Count('id'))
        )
        context['abas'] = [
            (Status.PENDENTE, 'Pendentes', contagem.get(Status.PENDENTE, 0)),
            (Status.APROVADO, 'Aprovadas', contagem.get(Status.APROVADO, 0)),
            (Status.RECUSADO, 'Recusadas', contagem.get(Status.RECUSADO, 0)),
            ('todas', 'Todas', sum(contagem.values())),
        ]
        context['status_atual'] = self.status_atual
        return context


class ResponderSolicitacaoView(OngRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        solicitacao = get_object_or_404(
            SolicitacaoAdocao.objects.select_related('pet'), pk=pk, pet__ong=request.user
        )
        form = RespostaForm(request.POST)
        if not form.is_valid():
            messages.error(request, 'Não foi possível registrar a resposta. Tente de novo.')
            return redirect(solicitacao)

        observacao = form.cleaned_data['observacao']
        try:
            if form.cleaned_data['acao'] == 'aprovar':
                recusadas = solicitacao.aprovar(observacao)
                mensagem = f'Adoção de {solicitacao.pet.nome} aprovada!'
                if recusadas:
                    mensagem += f' Os outros pedidos pendentes ({recusadas}) foram recusados automaticamente.'
                messages.success(request, mensagem)
            else:
                solicitacao.recusar(observacao)
                messages.info(request, 'Solicitação recusada.')
        except ValidationError as erro:
            messages.error(request, ' '.join(erro.messages))
        return redirect(solicitacao)


# ---------------------------------------------------------------------------
# Adotante e ONG
# ---------------------------------------------------------------------------
class SolicitacaoDetailView(LoginRequiredMixin, DetailView):
    template_name = 'adocoes/solicitacao_detail.html'
    context_object_name = 'solicitacao'

    def get_queryset(self):
        usuario = self.request.user
        # Só o adotante que pediu e a ONG dona do pet enxergam o pedido (os outros recebem 404)
        return SolicitacaoAdocao.objects.select_related('pet', 'pet__ong', 'adotante').filter(
            Q(adotante=usuario) | Q(pet__ong=usuario)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        solicitacao = self.object
        context['eh_ong_dona'] = solicitacao.pet.ong_id == self.request.user.pk
        if context['eh_ong_dona'] and solicitacao.status_pedido == Status.PENDENTE:
            context['form_resposta'] = RespostaForm()
            context['outras_pendentes'] = (
                solicitacao.pet.solicitacoes.filter(status_pedido=Status.PENDENTE)
                .exclude(pk=solicitacao.pk)
                .count()
            )
        return context


# ---------------------------------------------------------------------------
# Relatório (ONG)
# ---------------------------------------------------------------------------
def dados_do_relatorio(request):
    """
    Aplica os filtros do relatório e devolve (form, pets, solicitações).
    Usado pela tela e pela exportação em CSV, para os dois mostrarem a mesma coisa.
    """
    usuario = request.user
    # O superusuário enxerga a plataforma toda; cada ONG só os próprios dados
    pets = Pet.objects.all() if usuario.is_superuser else Pet.objects.filter(ong=usuario)

    filtro = RelatorioFiltroForm(request.GET or None)
    dados = filtro.cleaned_data if filtro.is_valid() else {}

    if dados.get('especie'):
        pets = pets.filter(especie=dados['especie'])

    solicitacoes = SolicitacaoAdocao.objects.filter(pet__in=pets).select_related('pet', 'adotante')
    if dados.get('data_inicio'):
        solicitacoes = solicitacoes.filter(data_solicitacao__date__gte=dados['data_inicio'])
    if dados.get('data_fim'):
        solicitacoes = solicitacoes.filter(data_solicitacao__date__lte=dados['data_fim'])
    if dados.get('status'):
        solicitacoes = solicitacoes.filter(status_pedido=dados['status'])

    return filtro, pets, solicitacoes


class RelatorioView(OngRequiredMixin, TemplateView):
    template_name = 'adocoes/relatorio.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        filtro, pets, solicitacoes = dados_do_relatorio(self.request)

        resumo_pets = pets.aggregate(
            ativos=Count('id', filter=Q(ativo=True)),
            disponiveis=Count('id', filter=Q(ativo=True, status=Pet.Status.DISPONIVEL)),
            em_processo=Count('id', filter=Q(ativo=True, status=Pet.Status.EM_PROCESSO)),
            adotados=Count('id', filter=Q(status=Pet.Status.ADOTADO)),
        )
        resumo_pedidos = solicitacoes.aggregate(
            total=Count('id'),
            pendentes=Count('id', filter=Q(status_pedido=Status.PENDENTE)),
            aprovados=Count('id', filter=Q(status_pedido=Status.APROVADO)),
            recusados=Count('id', filter=Q(status_pedido=Status.RECUSADO)),
        )
        respondidos = resumo_pedidos['aprovados'] + resumo_pedidos['recusados']
        taxa_aprovacao = round(resumo_pedidos['aprovados'] * 100 / respondidos) if respondidos else None

        mais_procurados = (
            solicitacoes.values('pet__id', 'pet__nome')
            .annotate(total=Count('id'))
            .order_by('-total', 'pet__nome')[:5]
        )
        por_especie = list(
            solicitacoes.values('pet__especie')
            .annotate(total=Count('id'), aprovados=Count('id', filter=Q(status_pedido=Status.APROVADO)))
            .order_by('-total')
        )
        for linha in por_especie:
            linha['especie'] = Pet.Especie(linha['pet__especie']).label

        # Resumo dos filtros em texto, para aparecer no relatório impresso
        dados = filtro.cleaned_data if filtro.is_valid() else {}
        filtros_usados = {
            'inicio': dados.get('data_inicio'),
            'fim': dados.get('data_fim'),
            'status': dict(Status.choices).get(dados.get('status'), 'Todos'),
            'especie': dict(Pet.Especie.choices).get(dados.get('especie'), 'Todas'),
        }

        context.update({
            'filtro': filtro,
            'filtros_usados': filtros_usados,
            'resumo_pets': resumo_pets,
            'resumo_pedidos': resumo_pedidos,
            'taxa_aprovacao': taxa_aprovacao,
            'mais_procurados': mais_procurados,
            'por_especie': por_especie,
            'solicitacoes': solicitacoes,
            'gerado_em': timezone.localtime(),
        })
        return context


def celula_segura(valor):
    """Evita CSV injection: o Excel trata como fórmula o texto que começa com = + - @."""
    texto = str(valor)
    if texto[:1] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + texto
    return texto


class RelatorioCsvView(OngRequiredMixin, View):
    def get(self, request):
        _, _, solicitacoes = dados_do_relatorio(request)

        nome_arquivo = f'relatorio-adocoes-{timezone.localdate():%Y-%m-%d}.csv'
        resposta = HttpResponse(content_type='text/csv; charset=utf-8')
        resposta['Content-Disposition'] = f'attachment; filename="{nome_arquivo}"'
        # BOM + ponto e vírgula: o Excel em português abre com acentos e colunas certas
        resposta.write('﻿')

        escritor = csv.writer(resposta, delimiter=';')
        escritor.writerow([
            'ID', 'Pet', 'Espécie', 'Adotante', 'E-mail do adotante',
            'Data da solicitação', 'Status', 'Observação da ONG',
        ])
        for solicitacao in solicitacoes:
            escritor.writerow([celula_segura(valor) for valor in (
                solicitacao.pk,
                solicitacao.pet.nome,
                solicitacao.pet.get_especie_display(),
                solicitacao.adotante.nome,
                solicitacao.adotante.email,
                timezone.localtime(solicitacao.data_solicitacao).strftime('%d/%m/%Y %H:%M'),
                solicitacao.get_status_pedido_display(),
                solicitacao.observacao_ong,
            )])
        return resposta
