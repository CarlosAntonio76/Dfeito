from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count
from django.utils.dateparse import parse_date

from dloja.models import Loja
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dlancar.models import Defeito, PedidoItem


# ==========================================================
# FUNÇÃO BASE DE FILTRO (usada por tudo)
# ==========================================================
def filtrar_itens(request):
    itens = PedidoItem.objects.select_related(
        "pedido__empresa",
        "produto__fabrica",
        "produto__marca",
    )

    empresa = request.GET.get("empresa")
    fabrica = request.GET.get("fabrica")
    marca = request.GET.get("marca")
    data_ini = request.GET.get("data_ini")
    data_fim = request.GET.get("data_fim")

    if empresa and empresa != "Todas":
        itens = itens.filter(pedido__empresa_id=empresa)

    if fabrica and fabrica != "Todas":
        itens = itens.filter(produto__fabrica_id=fabrica)

    if marca and marca != "Todas":
        itens = itens.filter(produto__marca_id=marca)

    if data_ini:
        itens = itens.filter(pedido__data_lancamento__date__gte=parse_date(data_ini))

    if data_fim:
        itens = itens.filter(pedido__data_lancamento__date__lte=parse_date(data_fim))

    return itens


# ==========================================================
# DASHBOARD PRINCIPAL
# ==========================================================
def dashboard(request):
    itens = filtrar_itens(request)

    # ---------- CARDS ----------
    total_itens = itens.count()
    total_empresas = itens.values("pedido__empresa").distinct().count()
    total_fabricas = itens.values("produto__fabrica").distinct().count()
    total_marcas = itens.values("produto__marca").distinct().count()

    # ---------- GRÁFICO: ITENS POR EMPRESA ----------
    por_empresa = (
        itens.values("pedido__empresa__razaosocial")
        .annotate(total=Count("id"))
        .order_by("-total")
    )

    labels_empresas = [i["pedido__empresa__razaosocial"] for i in por_empresa]
    valores_empresas = [i["total"] for i in por_empresa]

    # ---------- GRÁFICO: TOP 5 FABRICAS ----------
    por_fabrica = (
        itens.values("produto__fabrica__razaosocial")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )

    labels_fabricas = [i["produto__fabrica__razaosocial"] for i in por_fabrica]
    valores_fabricas = [i["total"] for i in por_fabrica]

    # ---------- GRÁFICO: TOP 5 MARCAS ----------
    por_marca = (
        itens.values("produto__marca__nome_marca")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )

    labels_marcas = [i["produto__marca__nome_marca"] for i in por_marca]
    valores_marcas = [i["total"] for i in por_marca]

    context = {
        # filtros
        "empresas": Loja.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "marcas": Marca.objects.all(),

        # cards
        "total_itens": total_itens,
        "total_empresas": total_empresas,
        "total_fabricas": total_fabricas,
        "total_marcas": total_marcas,

        # gráficos
        "labels_empresas": labels_empresas,
        "valores_empresas": valores_empresas,
        "labels_fabricas": labels_fabricas,
        "valores_fabricas": valores_fabricas,
        "labels_marcas": labels_marcas,
        "valores_marcas": valores_marcas,
    }

    return render(request, "dashboard.html", context)


# ==========================================================
# AJAX - ATUALIZA APENAS OS CARDS
# ==========================================================
def dashboard_cards_ajax(request):
    itens = filtrar_itens(request)

    context = {
        "total_itens": itens.count(),
        "total_empresas": itens.values("pedido__empresa").distinct().count(),
        "total_fabricas": itens.values("produto__fabrica").distinct().count(),
        "total_marcas": itens.values("produto__marca").distinct().count(),
    }

    html = render(
        request,
        "parciais/cards.html",
        context=context
    ).content.decode("utf-8")

    return JsonResponse({"html": html})


# ==========================================================
# AJAX - ATUALIZA APENAS OS GRÁFICOS
# ==========================================================
def dashboard_graficos_ajax(request):
    itens = filtrar_itens(request)

    por_empresa = (
        itens.values("pedido__empresa__razaosocial")
        .annotate(total=Count("id"))
        .order_by("-total")
    )

    por_fabrica = (
        itens.values("produto__fabrica__nome")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )

    por_marca = (
        itens.values("produto__marca__nome")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )

    context = {
        "labels_empresas": [i["pedido__empresa__razaosocial"] for i in por_empresa],
        "valores_empresas": [i["total"] for i in por_empresa],

        "labels_fabricas": [i["produto__fabrica__nome"] for i in por_fabrica],
        "valores_fabricas": [i["total"] for i in por_fabrica],

        "labels_marcas": [i["produto__marca__nome"] for i in por_marca],
        "valores_marcas": [i["total"] for i in por_marca],
    }

    html = render(
        request,
        "parciais/graficos.html",
        context=context
    ).content.decode("utf-8")

    return JsonResponse({"html": html})
