import json
import logging

from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dcores.models import Cores
from dloja.models import Loja
from dlancar.models import Defeito, PedidoItem
from dtamanhos.models import Tamanho
from dproduto.models import Produtos
from django.contrib.auth.models import User
from dauth.models import User
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.http.response import HttpResponseRedirect

from django.urls import reverse
from django.views.generic import CreateView

from django.forms import inlineformset_factory

from django.db import transaction
from django.contrib import messages
from django.db.models import Count, Sum
from django.http import JsonResponse

from .forms_atual import PedidoForm, PedidoItemForm, PedidoItemFormSet
from decimal import Decimal
from django.utils import timezone
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak



def listdefeito(request):
    if request.method == "GET":
        defeito = Defeito.objects.all()
        itens_defeito = PedidoItem.objects.all()
        context = {
            'defeito': defeito, 'itens': itens_defeito
        }
        return render(request, "lista.html", context)


ItemPedidoFormSet = inlineformset_factory(
    Defeito,
    PedidoItem,
    form=PedidoItemForm,
    extra=0,
    can_delete=True
)


def criar_pedido(request):
    if request.method == "POST":
        form = PedidoForm(request.POST)
        formset = PedidoItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            pedido = form.save(commit=False)
            pedido.usuario = request.user
            pedido.data_lancamento = timezone.now()
            pedido.save()
            formset.instance = pedido
            formset.save()
            messages.success(request, "Pedido salvo com sucesso!")
            return redirect("dlancar:pedido_detalhe", pk=pedido.pk)
        else:
            messages.error(request, "Corrija os erros antes de salvar.")
            #return redirect('dlancar:criar_pedido')
    else:
        #form = PedidoForm()
        form = PedidoForm(initial={"data_lancamento": timezone.now()})
        formset = PedidoItemFormSet()

    return render(request, "criar_pedido.html", {"form": form, "formset": formset, "produtos": Produtos.objects.all()})



def pedido_detalhe(request, pk):
    pedido = get_object_or_404(Defeito, pk=pk)
    total = sum(item.subtotal for item in pedido.itens.all())  # agora sem sum(item.subtotal() ()
    return render(request, "pedido_detalhe.html", {"pedido": pedido, "total": total})


from django.core.paginator import Paginator
from django.db.models import Q
from django.utils.dateparse import parse_date

from datetime import datetime, time

def lista_pedidos(request):
    query = request.GET.get("q", "")
    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")

    pedidos_list = Defeito.objects.all().order_by("-data_lancamento")

    # filtro de busca (empresa/número)
    if query:
        pedidos_list = pedidos_list.filter(
            Q(numero__icontains=query) |
            Q(empresa__razaosocial__icontains=query)
        )

    # converter strings para date
    if data_inicio:
        data_inicio = parse_date(data_inicio)
    if data_fim:
        data_fim = parse_date(data_fim)

    # aplicar intervalo
    if data_inicio:
        dt_inicio = datetime.combine(data_inicio, time.min)  # 00:00:00
        pedidos_list = pedidos_list.filter(data_lancamento__gte=dt_inicio)

    if data_fim:
        dt_fim = datetime.combine(data_fim, time.max)  # 23:59:59
        pedidos_list = pedidos_list.filter(data_lancamento__lte=dt_fim)

    # paginação
    paginator = Paginator(pedidos_list, 10)
    page_number = request.GET.get("page")
    pedidos = paginator.get_page(page_number)

    context = {
        "pedidos": pedidos,
        "query": query,
        "data_inicio": request.GET.get("data_inicio", ""),
        "data_fim": request.GET.get("data_fim", ""),
    }
    return render(request, "lista_pedidos.html", context)



##############################################################
from django.shortcuts import render
from django.http import HttpResponse
from django.utils.dateparse import parse_date
from django.contrib.auth.models import User
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime, timedelta
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import landscape, A4



def relatorio_filtro_view(request):
    context = {
        "empresas": Loja.objects.all(),
        "marcas": Marca.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "usuarios": User.objects.all(),
        "cores": Cores.objects.all(),
        "tamanho": Tamanho.objects.all(),
        "status_item": PedidoItem.objects.all()
    }
    return render(request, "relatorio_itens_filtro.html", context)


@login_required()
def relatorio_defeitos(request):
    empresa_id = request.GET.get("empresa")
    marca_id = request.GET.get("marca")
    fabrica_id = request.GET.get("fabrica")
    usuario_id = request.GET.get("usuario")
    data_inicial = request.GET.get("data_inicial")
    data_final = request.GET.get("data_final")

    pedidos = PedidoItem.objects.select_related("pedido", "produto", "pedido__empresa", "pedido__usuario")

    # Aplicar filtros
    if empresa_id and empresa_id != "todos":
        pedidos = pedidos.filter(pedido__empresa_id=empresa_id)
    if marca_id and marca_id != "todos":
        pedidos = pedidos.filter(produto__marca_id=marca_id)
    if fabrica_id and fabrica_id != "todos":
        pedidos = pedidos.filter(produto__fabrica_id=fabrica_id)
    if usuario_id and usuario_id != "todos":
        pedidos = pedidos.filter(pedido__usuario_id=usuario_id)
    if data_inicial and data_final:
        try:
            data_inicio = datetime.strptime(data_inicial, "%Y-%m-%d")
            data_fim = datetime.strptime(data_final, "%Y-%m-%d") + timedelta(days=1)
            pedidos = pedidos.filter(pedido__data_lancamento__range=(data_inicio, data_fim))
        except ValueError:
            pass

    if not pedidos.exists():
        return render(request, "relatorio_vazio.html")

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="relatorio_pedidos.pdf"'

    # Layout mais largo
    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        leftMargin=1 * cm,
        rightMargin=1 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )

    styles = getSampleStyleSheet()
    elementos = []

    usuario_logado = request.user.username if request.user.is_authenticated else "Anônimo"
    data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")

    titulo = Paragraph(
        f"<b>Relatório de Pedidos</b><br/><font size=9>Gerado por: {usuario_logado} - {data_geracao}</font>",
        styles["Title"],
    )
    elementos.append(titulo)
    elementos.append(Spacer(1, 0.3 * cm))

    # Exibir filtros usados
    filtros_info = []
    if empresa_id and empresa_id != "todos":
        filtros_info.append(f"Empresa: {Loja.objects.get(id=empresa_id).razaosocial}")
    if marca_id and marca_id != "todos":
        filtros_info.append(f"Marca: {Marca.objects.get(id=marca_id).nome_marca}")
    if fabrica_id and fabrica_id != "todos":
        filtros_info.append(f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial}")
    if usuario_id and usuario_id != "todos":
        filtros_info.append(f"Usuário: {User.objects.get(id=usuario_id).username}")
    if data_inicial and data_final:
        filtros_info.append(f"Período: {data_inicial} a {data_final}")

    for f in filtros_info:
        elementos.append(Paragraph(f, styles["Normal"]))
    elementos.append(Spacer(1, 0.5 * cm))

    # Cabeçalho da tabela
    colunas = ["Pedido", "Data", "Produto", "Marca", "Fábrica", "Qtd", "Preço", "Subtotal"]

    total_geral_qtd = total_geral_valor = 0
    total_pagina_qtd = total_pagina_valor = 0
    linhas_por_pagina = 25
    contador = 0
    data = [colunas]

    for item in pedidos:
        subtotal = item.quantidade * item.preco
        linha = [
            str(item.pedido.id),
            item.pedido.data_lancamento.strftime("%d/%m/%Y"),
            item.produto.descricao,
            item.produto.marca.nome_marca if item.produto.marca else "",
            item.produto.fabrica.razaosocial if item.produto.fabrica else "",
            f"{item.quantidade}",
            f"{item.preco:,.2f}",
            f"{subtotal:,.2f}",
        ]
        data.append(linha)

        total_geral_qtd += item.quantidade
        total_geral_valor += subtotal
        total_pagina_qtd += item.quantidade
        total_pagina_valor += subtotal
        contador += 1

        # Se atingir limite da página, imprime subtotal e reinicia
        if contador % linhas_por_pagina == 0:
            data.append(["", "", "", "", "Subtotal pág.:", f"{total_pagina_qtd}", "", f"{total_pagina_valor:,.2f}"])
            tabela = Table(
                data,
                colWidths=[2*cm, 2.5*cm, 6*cm, 3*cm, 3.5*cm, 2*cm, 2.5*cm, 3*cm]
            )
            tabela.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E8B57")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                ("BOX", (0, 0), (-1, -1), 0, colors.white),
                ("INNERGRID", (0, 0), (-1, -1), 0, colors.white),
            ]))
            elementos.append(tabela)
            elementos.append(PageBreak())
            # Reinicia os dados e totais da página
            data = [colunas]
            total_pagina_qtd = total_pagina_valor = 0

    # Última página
    data.append(["", "", "", "", "Subtotal pág.:", f"{total_pagina_qtd}", "", f"{total_pagina_valor:,.2f}"])
    data.append(["", "", "", "", "Total geral:", f"{total_geral_qtd}", "", f"{total_geral_valor:,.2f}"])

    tabela_final = Table(
        data,
        colWidths=[2*cm, 2.5*cm, 6*cm, 3*cm, 3.5*cm, 2*cm, 2.5*cm, 3*cm]
    )
    tabela_final.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E8B57")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("BOX", (0, 0), (-1, -1), 0, colors.white),
        ("INNERGRID", (0, 0), (-1, -1), 0, colors.white),
    ]))
    elementos.append(tabela_final)

    # Rodapé com número da página
    def rodape(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(28 * cm, 1 * cm, f"Página {doc.page}")
        canvas.restoreState()

    doc.build(elementos, onLaterPages=rodape, onFirstPage=rodape)
    return response
