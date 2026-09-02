from django.shortcuts import render
from django.db.models import Count, Sum, Avg, Q
from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required

from dloja.models import Loja
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dlancar.models import Defeito, PedidoItem

# ---------------------------
# DASHBOARD PRINCIPAL (HTML)
# ---------------------------
import json

@login_required(login_url='/auth/logar')
def dashboard(request):
    template_name = 'dashboard.html'
    contexto = montar_contexto_dashboard(request)

    # 🔥 JSON para os gráficos iniciais
    contexto["contexto_graficos_json"] = json.dumps({
        "labels_empresa": contexto["labels_empresa"],
        "valores_empresa": contexto["valores_empresa"],
        "labels_fabrica": contexto["labels_fabrica"],
        "valores_fabrica": contexto["valores_fabrica"],
        "labels_marca": contexto["labels_marca"],
        "valores_marca": contexto["valores_marca"],

        "labels_media_marca": contexto["labels_media_marca"],
        "valores_media_marca": contexto["valores_media_marca"],
        "labels_media_fabrica": contexto["labels_media_fabrica"],
        "valores_media_fabrica": contexto["valores_media_fabrica"],


    })

    return render(request, template_name, contexto)

# -------------------------------------
# AJAX – ATUALIZA SOMENTE OS GRÁFICOS
# -------------------------------------
@login_required(login_url='/auth/logar')
def dashboard_graficos_ajax(request):
    contexto = montar_contexto_dashboard(request)

    html = render_to_string("parciais/graficos.html", contexto, request)

    return JsonResponse({
        "html": html,

        # 🔥 Dados para o JS montar os gráficos
        "labels_empresa": contexto["labels_empresa"],
        "valores_empresa": contexto["valores_empresa"],
        "labels_fabrica": contexto["labels_fabrica"],
        "valores_fabrica": contexto["valores_fabrica"],
        "labels_marca": contexto["labels_marca"],
        "valores_marca": contexto["valores_marca"],

        "labels_media_marca": contexto["labels_media_marca"],
        "valores_media_marca": contexto["valores_media_marca"],
         "labels_media_fabrica": contexto["labels_media_fabrica"],
        "valores_media_fabrica": contexto["valores_media_fabrica"],


    })

# -------------------------------------
# AJAX – ATUALIZA SOMENTE OS CARDS
# -------------------------------------
def dashboard_cards_ajax(request):
    contexto = montar_contexto_dashboard(request)
    html = render_to_string("parciais/cards.html", contexto, request)
    return JsonResponse({'html': html})


# ==================================================
#  FUNÇÃO QUE MONTA FILTROS, CARDS E GRÁFICOS
# ==================================================
def montar_contexto_dashboard(request):

    # ----------------------
    # FILTROS
    # ----------------------
    filtros = Q()

    empresa_id = request.GET.get("empresa")
    fabrica_id = request.GET.get("fabrica")
    marca_id = request.GET.get("marca")
    data_ini = request.GET.get("data_ini")
    data_fim = request.GET.get("data_fim")

    if empresa_id:
        filtros &= Q(pedido__empresa_id=empresa_id)
    if fabrica_id:
        filtros &= Q(produto__fabrica_id=fabrica_id)
    if marca_id:
        filtros &= Q(produto__marca_id=marca_id)
    if data_ini:
        filtros &= Q(pedido__data_lancamento__gte=data_ini)
    if data_fim:
        filtros &= Q(pedido__data_lancamento__lte=data_fim)

    base = PedidoItem.objects.filter(filtros)

    # ----------------------
    # CARDS DO TOPO
    #-----------------------
    total_itens = base.aggregate(sum=Sum("quantidade"))["sum"] or 0
    total_fabricas = base.values("produto__fabrica").distinct().count()
    total_marcas = base.values("produto__marca").distinct().count()
    total_empresas = base.values("pedido__empresa").distinct().count()


    # ----------------------
    # GRÁFICOS
    # ----------------------

    # Empresa
    grp_empresa = (
        base.values("pedido__empresa__razaosocial")
        .annotate(total=Count("id"))
        .order_by("-total")
    )
    labels_empresa = [x["pedido__empresa__razaosocial"] for x in grp_empresa]
    valores_empresa = [x["total"] for x in grp_empresa]

    # Fábrica – top 5
    grp_fabrica = (
        base.values("produto__fabrica__razaosocial")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )
    labels_fabrica = [x["produto__fabrica__razaosocial"] for x in grp_fabrica]
    valores_fabrica = [x["total"] for x in grp_fabrica]

    # Marca – top 5
    grp_marca = (
        base.values("produto__marca__nome_marca")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )
    labels_marca = [x["produto__marca__nome_marca"] for x in grp_marca]
    valores_marca = [x["total"] for x in grp_marca]


    media_fabrica = base.values("produto__fabrica__razaosocial") \
                        .annotate(media=Avg("quantidade")) \
                        .order_by("-media")[:5]

    labels_media_fabrica = [m["produto__fabrica__razaosocial"] for m in media_fabrica]
    valores_media_fabrica = [m["media"] for m in media_fabrica]

    # Média por marca
    media_marca = base.values("produto__marca__nome_marca") \
                    .annotate(media=Avg("quantidade")) \
                    .order_by("-media")[:5]

    labels_media_marca = [m["produto__marca__nome_marca"] for m in media_marca]
    valores_media_marca = [m["media"] for m in media_marca]



    return {
        # CARDS
        "total_itens": total_itens,
        "total_fabricas": total_fabricas,
        "total_marcas": total_marcas,
        "total_empresas": total_empresas,


        # GRÁFICOS
        "labels_empresa": labels_empresa,
        "valores_empresa": valores_empresa,
        "labels_fabrica": labels_fabrica,
        "valores_fabrica": valores_fabrica,
        "labels_marca": labels_marca,
        "valores_marca": valores_marca,

        "labels_media_fabrica": labels_media_fabrica,
        "valores_media_fabrica": valores_media_fabrica,
        "labels_media_marca": labels_media_marca,
        "valores_media_marca": valores_media_marca,

        # Dados filtros
        "empresas": Loja.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "marcas": Marca.objects.all(),
    }


# ------------------------------------------------------
# EXPORTAR PARA CSV
# ------------------------------------------------------
def dashboard_export_csv(request):
    contexto = montar_contexto_dashboard(request)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=dashboard.csv"

    response.write("categoria,valor\n")

    for l, v in zip(contexto["labels_empresa"], contexto["valores_empresa"]):
        response.write(f"Empresa: {l},{v}\n")

    for l, v in zip(contexto["labels_fabrica"], contexto["valores_fabrica"]):
        response.write(f"Fabrica: {l},{v}\n")

    for l, v in zip(contexto["labels_marca"], contexto["valores_marca"]):
        response.write(f"Marca: {l},{v}\n")

    return response
