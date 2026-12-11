from django.shortcuts import render

from pets.models import Pet
from usuarios.models import Usuario


def home(request):
    disponiveis = Pet.objects.filter(ativo=True, status=Pet.Status.DISPONIVEL)
    contexto = {
        'pets_recentes': disponiveis.select_related('ong')[:6],
        'total_disponiveis': disponiveis.count(),
        'total_adotados': Pet.objects.filter(status=Pet.Status.ADOTADO).count(),
        # "Parceira" = ONG que já cadastrou pelo menos um pet
        'total_ongs': Usuario.objects.filter(pets__isnull=False).distinct().count(),
    }
    return render(request, 'home.html', contexto)
