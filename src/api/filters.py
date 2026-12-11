import django_filters

from pets.models import Pet


class PetFilter(django_filters.FilterSet):
    """
    Filtros da listagem de animais. Aceita minúsculas, como no contrato
    (?especie=cao&porte=pequeno).
    """

    especie = django_filters.CharFilter(field_name='especie', lookup_expr='iexact')
    porte = django_filters.CharFilter(field_name='porte', lookup_expr='iexact')
    cidade = django_filters.CharFilter(field_name='ong__cidade', lookup_expr='icontains')
    uf = django_filters.CharFilter(field_name='ong__uf', lookup_expr='iexact')
    disponivel = django_filters.BooleanFilter(method='filtrar_disponivel', label='Somente não adotados')

    class Meta:
        model = Pet
        fields = ['especie', 'porte', 'cidade', 'uf', 'vacina_em_dia', 'castrado', 'disponivel']

    def filtrar_disponivel(self, queryset, name, valor):
        if valor is None:
            return queryset
        adotado = Pet.Status.ADOTADO
        return queryset.exclude(status=adotado) if valor else queryset.filter(status=adotado)
