from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AnimalForm
from .models import Animal


def perfil_do_usuario(user):
    return getattr(user, "perfil", None)


def animais_permitidos(user):
    perfil = perfil_do_usuario(user)
    if perfil is None:
        return Animal.objects.none()
    if perfil.tipo == "admin":
        return Animal.objects.all()
    return Animal.objects.filter(organizacao=perfil.organizacao)


@login_required
def lista(request):
    animais = animais_permitidos(request.user).select_related("organizacao")
    return render(request, "animais/lista.html", {"animais": animais})


@login_required
def criar(request):
    perfil = perfil_do_usuario(request.user)
    if perfil is None:
        raise PermissionDenied
    eh_admin = perfil.tipo == "admin"
    if not eh_admin and perfil.organizacao is None:
        raise PermissionDenied

    form = AnimalForm(request.POST or None)
    if not eh_admin:
        del form.fields["organizacao"]

    if form.is_valid():
        animal = form.save(commit=False)
        if not eh_admin:
            animal.organizacao = perfil.organizacao
        animal.save()
        messages.success(request, "Animal cadastrado.")
        return redirect("animais:lista")
    return render(request, "animais/form.html", {"form": form, "titulo": "Novo animal"})


@login_required
def editar(request, pk):
    animal = get_object_or_404(animais_permitidos(request.user), pk=pk)
    eh_admin = request.user.perfil.tipo == "admin"

    form = AnimalForm(request.POST or None, instance=animal)
    if not eh_admin:
        del form.fields["organizacao"]

    if form.is_valid():
        form.save()
        messages.success(request, "Animal atualizado.")
        return redirect("animais:lista")
    return render(request, "animais/form.html", {"form": form, "titulo": "Editar animal"})


@login_required
def excluir(request, pk):
    animal = get_object_or_404(animais_permitidos(request.user), pk=pk)
    if request.method == "POST":
        animal.delete()
        messages.success(request, "Animal excluído.")
        return redirect("animais:lista")
    return render(request, "animais/confirmar_exclusao.html", {"animal": animal})