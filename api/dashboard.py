from datetime import date, datetime, timedelta

from django.apps import apps
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ajudapet.models import Movimentacao
from animais.models import Animal
from voluntpet.models import Voluntario

from .permissoes import (
    animais_do_usuario,
    filtrar_por_org,
    perfil_de,
    produtos_do_usuario,
    voluntarios_do_usuario,
)

DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def campo_data(modelo, candidatos):
    nomes = [f.name for f in modelo._meta.get_fields()]
    for nome in candidatos:
        if nome in nomes:
            return nome
    return None


def contar(datas, hoje):
    lista = []
    for d in datas:
        if isinstance(d, datetime):
            d = d.date()
        if d:
            lista.append(d)
    dias = [hoje - timedelta(days=6 - i) for i in range(7)]
    semana = ([DIAS[d.weekday()] for d in dias], [sum(1 for x in lista if x == d) for d in dias])
    mes_l, mes_v = [], []
    for i in range(4):
        fim = hoje - timedelta(days=7 * (3 - i))
        ini = fim - timedelta(days=6)
        mes_l.append(f"Semana {i + 1}")
        mes_v.append(sum(1 for x in lista if ini <= x <= fim))
    ano = (MESES, [sum(1 for x in lista if x.year == hoje.year and x.month == m) for m in range(1, 13)])
    anos = list(range(hoje.year - 3, hoje.year + 1))
    tudo = ([str(a) for a in anos], [sum(1 for x in lista if x.year == a) for a in anos])
    return {"week": semana, "month": (mes_l, mes_v), "year": ano, "all": tudo}


def modelo_por_nome(nome):
    for modelo in apps.get_models():
        if modelo._meta.object_name == nome:
            return modelo
    return None


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def resumo(request):
    user = request.user
    hoje = date.today()
    perfil = perfil_de(user)

    animais = animais_do_usuario(user)
    situacoes = dict(Animal._meta.get_field("situacao").choices)
    por_situacao = {}
    for a in animais.values_list("situacao", flat=True):
        por_situacao[a] = por_situacao.get(a, 0) + 1

    campo_ent = campo_data(Animal, ["data_entrada", "data_cadastro", "criado_em"])
    campo_ado = campo_data(Animal, ["data_adocao"]) or campo_ent
    datas_ent = list(animais.values_list(campo_ent, flat=True)) if campo_ent else []
    datas_ado = (
        list(animais.filter(situacao="adotado").values_list(campo_ado, flat=True)) if campo_ado else []
    )
    ent = contar(datas_ent, hoje)
    ado = contar(datas_ado, hoje)
    movimentos = {
        p: {"labels": ent[p][0], "entries": ent[p][1], "adoptions": ado[p][1]} for p in ent
    }

    doacoes_qs = filtrar_por_org(
        Movimentacao.objects.filter(tipo="entrada"), user, "produto__organizacao"
    )
    doa = contar(list(doacoes_qs.values_list("data", flat=True)), hoje)
    doacoes = {p: {"labels": doa[p][0], "values": doa[p][1]} for p in doa}

    produtos = list(produtos_do_usuario(user).order_by("nome")[:8])
    estoque = {"labels": [p.nome for p in produtos], "values": [p.saldo() for p in produtos]}
    estoque_baixo = [p.nome for p in produtos_do_usuario(user) if p.saldo() <= p.estoque_minimo]

    Registro = modelo_por_nome("RegistroSaude")
    pendentes = 0
    compromissos = []
    if Registro is not None:
        registros = filtrar_por_org(Registro.objects.all(), user, "animal__organizacao").filter(
            data_retorno__isnull=False
        )
        pendentes = registros.filter(data_retorno__lte=hoje + timedelta(days=7)).count()
        for r in registros.filter(data_retorno__gte=hoje).select_related("animal").order_by("data_retorno")[:3]:
            compromissos.append({
                "title": f"Retorno veterinário: {r.animal.nome}",
                "description": r.data_retorno.strftime("%d/%m/%Y"),
                "type": "calendar",
            })

    alertas = []
    if pendentes:
        alertas.append({
            "title": "Retornos veterinários",
            "description": f"{pendentes} retorno(s) vencido(s) ou nos próximos 7 dias.",
            "type": "warning",
        })
    if estoque_baixo:
        alertas.append({
            "title": "Estoque baixo",
            "description": "Abaixo do mínimo: " + ", ".join(estoque_baixo[:3]) + ".",
            "type": "danger",
        })
    if not alertas:
        alertas.append({"title": "Tudo em dia", "description": "Nenhum alerta no momento.", "type": "success"})

    atividades = []
    for a in animais.order_by("-id")[:2]:
        atividades.append({"title": "Animal cadastrado", "description": a.nome, "type": "paw"})
    for m in doacoes_qs.select_related("produto").order_by("-id")[:2]:
        atividades.append({
            "title": "Doação registrada",
            "description": f"{m.quantidade} x {m.produto.nome}",
            "type": "gift",
        })

    organizacao = getattr(perfil, "organizacao", None) if perfil else None
    nome = user.get_full_name() or user.username

    return Response({
        "isDemo": False,
        "organization": {"name": getattr(organizacao, "nome", None) or "Todas as organizações"},
        "user": {
            "name": nome,
            "role": "Administrador" if perfil and perfil.tipo == "admin" else "Organização",
        },
        "summary": {
            "totalAnimals": animais.count(),
            "totalAdoptions": por_situacao.get("adotado", 0),
            "pendingCare": pendentes,
            "activeFosters": por_situacao.get("lar_temporario", 0),
            "activeVolunteers": voluntarios_do_usuario(user).filter(ativo=True).count(),
            "totalDonations": doacoes_qs.count(),
        },
        "charts": {
            "animalsByStatus": {
                "labels": [situacoes.get(k, k) for k in por_situacao],
                "values": list(por_situacao.values()),
            },
            "animalMovements": movimentos,
            "donations": doacoes,
            "stock": estoque,
        },
        "alerts": alertas,
        "appointments": compromissos,
        "activities": atividades,
    })