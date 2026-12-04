from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import redirect, render

from .forms import DoadorForm, MovimentacaoForm, ProdutoForm
from .models import Doador, Movimentacao, Produto


def perfil_do(user):
    return getattr(user, "perfil", None)


def eh_admin(user):
    perfil = perfil_do(user)
    return perfil is not None and perfil.tipo == "admin"


def organizacao_do(user):
    perfil = perfil_do(user)
    return perfil.organizacao if perfil else None


def exigir_perfil(user):
    perfil = perfil_do(user)
    if perfil is None:
        raise PermissionDenied
    if perfil.tipo != "admin" and perfil.organizacao is None:
        raise PermissionDenied


def doadores_permitidos(user):
    if eh_admin(user):
        return Doador.objects.all()
    org = organizacao_do(user)
    if org is None:
        return Doador.objects.none()
    return Doador.objects.filter(organizacao=org)


def produtos_permitidos(user):
    if eh_admin(user):
        return Produto.objects.all()
    org = organizacao_do(user)
    if org is None:
        return Produto.objects.none()
    return Produto.objects.filter(organizacao=org)


def movimentacoes_permitidas(user):
    qs = Movimentacao.objects.select_related("produto", "doador")
    if eh_admin(user):
        return qs
    org = organizacao_do(user)
    if org is None:
        return qs.none()
    return qs.filter(produto__organizacao=org)


def cadastrar(request, form_class, titulo, destino):
    exigir_perfil(request.user)
    admin = eh_admin(request.user)
    form = form_class(request.POST or None)
    if not admin:
        del form.fields["organizacao"]
    if form.is_valid():
        objeto = form.save(commit=False)
        if not admin:
            objeto.organizacao = organizacao_do(request.user)
        objeto.save()
        messages.success(request, "Cadastro realizado.")
        return redirect(destino)
    return render(request, "ajudapet/form.html", {
        "form": form, "titulo": titulo, "voltar": destino,
    })


@login_required
def produtos(request):
    consulta = produtos_permitidos(request.user).select_related("organizacao").annotate(
        entradas=Coalesce(Sum("movimentacoes__quantidade", filter=Q(movimentacoes__tipo="entrada")), 0),
        saidas=Coalesce(Sum("movimentacoes__quantidade", filter=Q(movimentacoes__tipo="saida")), 0),
    )
    todos = []
    for p in consulta:
        p.saldo_atual = p.entradas - p.saidas
        p.baixo = p.saldo_atual <= p.estoque_minimo
        todos.append(p)
    total_baixo = sum(1 for p in todos if p.baixo)
    so_baixo = request.GET.get("baixo") == "1"
    itens = [p for p in todos if p.baixo] if so_baixo else todos
    return render(request, "ajudapet/produtos.html", {
        "produtos": itens,
        "total_baixo": total_baixo,
        "so_baixo": so_baixo,
        "admin": eh_admin(request.user),
    })


@login_required
def produto_criar(request):
    return cadastrar(request, ProdutoForm, "Novo produto", "ajudapet:produtos")


@login_required
def doadores(request):
    return render(request, "ajudapet/doadores.html", {
        "doadores": doadores_permitidos(request.user).select_related("organizacao"),
        "admin": eh_admin(request.user),
    })


@login_required
def doador_criar(request):
    return cadastrar(request, DoadorForm, "Novo doador", "ajudapet:doadores")


@login_required
def movimentacoes(request):
    lista = movimentacoes_permitidas(request.user)
    tipo = request.GET.get("tipo", "")
    if tipo in dict(Movimentacao.TIPOS):
        lista = lista.filter(tipo=tipo)
    return render(request, "ajudapet/movimentacoes.html", {"movimentacoes": lista, "tipo": tipo})


@login_required
def movimentacao_criar(request):
    exigir_perfil(request.user)
    form = MovimentacaoForm(request.POST or None, initial={"data": date.today()})
    form.fields["produto"].queryset = produtos_permitidos(request.user)
    form.fields["doador"].queryset = doadores_permitidos(request.user)
    if form.is_valid():
        mov = form.save(commit=False)
        if mov.doador and mov.doador.organizacao_id != mov.produto.organizacao_id:
            form.add_error("doador", "Esse doador é de outra organização.")
        elif mov.tipo == "saida" and mov.quantidade > mov.produto.saldo():
            form.add_error("quantidade", f"Estoque insuficiente. Saldo atual: {mov.produto.saldo()}.")
        else:
            mov.save()
            messages.success(request, "Movimentação registrada.")
            return redirect("ajudapet:movimentacoes")
    return render(request, "ajudapet/form.html", {
        "form": form, "titulo": "Nova movimentação", "voltar": "ajudapet:movimentacoes",
    })