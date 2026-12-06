from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import OrganizacaoForm
from .models import Organizacao
from .servicos import CepError, consultar_cep


def somente_admin(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        perfil = getattr(request.user, "perfil", None)
        if perfil is None or perfil.tipo != "admin":
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


@somente_admin
def lista(request):
    organizacoes = Organizacao.objects.all().order_by("nome")
    return render(request, "organizacoes/lista.html", {"organizacoes": organizacoes})


@somente_admin
def criar(request):
    form = OrganizacaoForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Organização cadastrada.")
        return redirect("organizacoes:lista")
    return render(request, "organizacoes/form.html", {"form": form, "titulo": "Nova organização"})


@somente_admin
def editar(request, pk):
    organizacao = get_object_or_404(Organizacao, pk=pk)
    form = OrganizacaoForm(request.POST or None, instance=organizacao)
    if form.is_valid():
        form.save()
        messages.success(request, "Organização atualizada.")
        return redirect("organizacoes:lista")
    return render(request, "organizacoes/form.html", {"form": form, "titulo": "Editar organização"})


@login_required
def buscar_cep(request):
    try:
        dados = consultar_cep(request.GET.get("cep", ""))
    except CepError as erro:
        return JsonResponse({"erro": str(erro)}, status=400)
    return JsonResponse(dados)