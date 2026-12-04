from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from animais.views import animais_permitidos

from .forms import RegistroSaudeForm
from .models import RegistroSaude


def registros_permitidos(user):
    return RegistroSaude.objects.filter(
        animal__in=animais_permitidos(user)
    ).select_related("animal")


@login_required
def lista(request):
    registros = registros_permitidos(request.user)
    tipo = request.GET.get("tipo", "")
    if tipo in dict(RegistroSaude.TIPOS):
        registros = registros.filter(tipo=tipo)
    hoje = date.today()
    return render(request, "petcare/lista.html", {
        "registros": registros,
        "tipo": tipo,
        "hoje": hoje,
        "limite": hoje + timedelta(days=7),
    })


@login_required
def criar(request):
    form = RegistroSaudeForm(request.POST or None)
    form.fields["animal"].queryset = animais_permitidos(request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Registro cadastrado.")
        return redirect("petcare:lista")
    return render(request, "petcare/form.html", {"form": form, "titulo": "Novo registro"})


@login_required
def editar(request, pk):
    registro = get_object_or_404(registros_permitidos(request.user), pk=pk)
    form = RegistroSaudeForm(request.POST or None, instance=registro)
    form.fields["animal"].queryset = animais_permitidos(request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Registro atualizado.")
        return redirect("petcare:lista")
    return render(request, "petcare/form.html", {"form": form, "titulo": "Editar registro"})


@login_required
def excluir(request, pk):
    registro = get_object_or_404(registros_permitidos(request.user), pk=pk)
    if request.method == "POST":
        registro.delete()
        messages.success(request, "Registro excluído.")
        return redirect("petcare:lista")
    return render(request, "petcare/confirmar_exclusao.html", {"registro": registro})