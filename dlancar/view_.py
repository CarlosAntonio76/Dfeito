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

from django.http import FileResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime
from io import BytesIO
from reportlab.lib.styles import getSampleStyleSheet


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
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)

def relatorio_filtro_view(request):
    context = {
        "empresas": Loja.objects.all(),
        "marcas": Marca.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "usuarios": User.objects.all(),
        "cores": Cores.objects.all(),
        "tamanho": Tamanho.objects.all(),
        "status_item": PedidoItem.CHOICE_STATUS
    }
    return render(request, "relatorio_itens_filtro.html", context)

    
def relatorio_defeitos(request):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    largura, altura = A4
    margem_esq = 40
    margem_dir = largura - 40
    linha_y = altura - 100

    # -------------------------------
    # Cabeçalho
    # -------------------------------
    def cabecalho():
        p.setFillColorRGB(0.0, 0.3, 0.0)
        p.rect(0, altura - 60, largura, 60, fill=True)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(150, altura - 40, "RELATÓRIO DE PRODUTOS COM DEFEITO")
        p.setFillColor(colors.black)
        p.setFont("Helvetica", 9)

    # -------------------------------
    # Rodapé
    # -------------------------------
    def rodape(pagina, total_paginas):
        p.setFont("Helvetica", 8)
        p.setFillColor(colors.gray)
        p.drawRightString(margem_dir, 30, f"Página {pagina} de {total_paginas}")
        p.setFillColor(colors.black)

    # -------------------------------
    # Filtros aplicados
    # -------------------------------
    empresa_id = request.GET.get("empresa")
    marca_id = request.GET.get("marca")
    fabrica_id = request.GET.get("fabrica")
    usuario_id = request.GET.get("usuario")
    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")

    itens = PedidoItem.objects.select_related(
        "pedido", "produto", "produto__marca", "produto__fabrica"
    ).all()

    if empresa_id and empresa_id != "todos":
        itens = itens.filter(pedido__empresa_id=empresa_id)
    if marca_id and marca_id != "todos":
        itens = itens.filter(produto__marca_id=marca_id)
    if fabrica_id and fabrica_id != "todos":
        itens = itens.filter(produto__fabrica_id=fabrica_id)
    if usuario_id and usuario_id != "todos":
        itens = itens.filter(pedido__usuario_id=usuario_id)
    if data_inicio and data_fim:
        try:
            data_i = datetime.strptime(data_inicio, "%Y-%m-%d")
            data_f = datetime.strptime(data_fim, "%Y-%m-%d")
            itens = itens.filter(pedido__data_lancamento__date__range=(data_i, data_f))
        except ValueError:
            pass

    if not itens.exists():
        return render(request, "relatorio_vazio.html")

    # -------------------------------
    # Cabeçalho inicial
    # -------------------------------
    cabecalho()

    # Filtros no topo direito
    p.setFont("Helvetica", 9)
    filtro_y = altura - 80
    filtros = []
    if empresa_id and empresa_id != "todos":
        filtros.append(f"Empresa: {Loja.objects.get(id=empresa_id).razaosocial}")
    if marca_id and marca_id != "todos":
        filtros.append(f"Marca: {Marca.objects.get(id=marca_id).nome_marca}")
    if fabrica_id and fabrica_id != "todos":
        filtros.append(f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial}")
    if usuario_id and usuario_id != "todos":
        filtros.append(f"Usuário: {User.objects.get(id=usuario_id).username}")
        
    if data_inicio and data_fim:
        filtros.append(f"Período: {data_inicio} a {data_fim}")
    if not filtros:
        filtros.append("Todos os registros")

    for f in filtros:
        p.drawRightString(margem_dir, filtro_y, f)
        filtro_y -= 12

    # -------------------------------
    # Cabeçalho da tabela
    # -------------------------------
    linha_y -= 30
    p.setFont("Helvetica-Bold", 9)
    p.drawString(margem_esq, linha_y, "Nº Pedido")
    p.drawString(margem_esq + 60, linha_y, "Data")
    p.drawString(margem_esq + 110, linha_y, "Produto")
    p.drawString(margem_esq + 280, linha_y, "Fábrica")
    p.drawString(margem_esq + 400, linha_y, "Marca")
    p.drawRightString(margem_dir - 130, linha_y, "Qtde")
    p.drawRightString(margem_dir - 70, linha_y, "Preço (R$)")
    p.drawRightString(margem_dir, linha_y, "Subtotal (R$)")

    linha_y -= 10
    p.line(margem_esq, linha_y, margem_dir, linha_y)
    linha_y -= 15

    # -------------------------------
    # Linhas do relatório
    # -------------------------------
    total_geral_qtde = 0
    total_geral_valor = 0
    total_paginas = 1
    pagina = 1
    linhas_por_pagina = 35
    linha_contador = 0

    for item in itens:
        if linha_y < 80:  # quebra de página
            rodape(pagina, total_paginas)
            p.showPage()
            cabecalho()
            linha_y = altura - 100
            p.setFont("Helvetica-Bold", 9)
            p.drawString(margem_esq, linha_y, "Nº Pedido")
            p.drawString(margem_esq + 60, linha_y, "Data")
            p.drawString(margem_esq + 110, linha_y, "Produto")
            p.drawString(margem_esq + 280, linha_y, "Fábrica")
            p.drawString(margem_esq + 400, linha_y, "Marca")
            p.drawRightString(margem_dir - 130, linha_y, "Qtde")
            p.drawRightString(margem_dir - 70, linha_y, "Preço ($)")
            p.drawRightString(margem_dir, linha_y, "Subtotal (R$)")
            linha_y -= 25
            p.setFont("Helvetica", 9)
            pagina += 1
            linha_contador = 0

        subtotal = float(item.quantidade) * float(item.preco)
        p.setFont("Helvetica", 8)
        p.drawString(margem_esq, linha_y, str(item.pedido.id))
        p.drawString(margem_esq + 60, linha_y, item.pedido.data_lancamento.strftime("%d/%m/%Y"))
        p.drawString(margem_esq + 110, linha_y, item.produto.descricao[:30])
        p.drawString(margem_esq + 280, linha_y, item.produto.fabrica.razaosocial[:15] if item.produto.fabrica else "")
        p.drawString(margem_esq + 400, linha_y, item.produto.marca.nome_marca[:12] if item.produto.marca else "")
        p.drawRightString(margem_dir - 130, linha_y, f"{item.quantidade:.0f}")
        p.drawRightString(margem_dir - 70, linha_y, f"{item.preco:.2f}")
        p.drawRightString(margem_dir, linha_y, f"{subtotal:.2f}")

        total_geral_qtde += item.quantidade
        total_geral_valor += subtotal

        linha_y -= 13
        linha_contador += 1

    # -------------------------------
    # Totais gerais
    # -------------------------------
    p.setFont("Helvetica-Bold", 9)
    p.line(margem_esq, linha_y - 5, margem_dir, linha_y - 5)
    linha_y -= 20
    p.drawRightString(margem_dir - 70, linha_y, f"Total Qtde: {total_geral_qtde:.0f}")
    p.drawRightString(margem_dir, linha_y, f"Total Geral: R$ {total_geral_valor:.2f}")

    # -------------------------------
    # Rodapé final
    # -------------------------------
    usuario = request.user.username if request.user.is_authenticated else "Desconhecido"
    data_atual = datetime.now().strftime("%d/%m/%Y %H:%M")
    p.setFont("Helvetica", 8)
    p.drawRightString(margem_dir, 45, f"Gerado por: {usuario} em {data_atual}")

    rodape(pagina, pagina)
    p.showPage()
    p.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename="relatorio_pedidos.pdf")
