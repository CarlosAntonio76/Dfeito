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
from reportlab.lib.styles import getSampleStyleSheet
from django.shortcuts import render
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from datetime import datetime


def relatorio_filtro_view(request):
    context = {
        "empresas": Loja.objects.all(),
        "marcas": Marca.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "usuarios": User.objects.all(),
        "cores": Cores.objects.all(),
        "tamanho": Tamanho.objects.all(),
    }
    return render(request, "relatorio_itens_filtro.html", context)


def relatorio_defeitos(request):
    # Filtros
    raw_inicio = request.GET.get("data_inicio", "")
    raw_fim = request.GET.get("data_fim", "")

    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")
    empresa_id = request.GET.get("empresa")
    marca_id = request.GET.get("marca")
    fabrica_id = request.GET.get("fabrica")
    usuario_id = request.GET.get("usuario")

    cor_id = request.GET.get('cor')
    tamanho_id = request.GET.get('tamanho')


    pedidos = Defeito.objects.all().select_related('empresa', 'usuario')
    itens = PedidoItem.objects.select_related('pedido', 'produto', 'produto__cor', 'produto__tamanho', 'produto__marca', 'produto__fabrica')

    if data_inicio and data_fim:
        pedidos = pedidos.filter(data_lancamento__range=[data_inicio, data_fim])
        itens = itens.filter(pedido__data_lancamento__range=[data_inicio, data_fim])

    if cor_id:
        itens = itens.filter(produto__cor_id=cor_id)

    if tamanho_id:
        itens = itens.filter(produto__tamanho_id=tamanho_id)

    if empresa_id:
        pedidos = pedidos.filter(empresa_id=empresa_id)
        itens = itens.filter(pedido__empresa_id=empresa_id)

    if marca_id:
        itens = itens.filter(produto__marca_id=marca_id)

    if fabrica_id:
        itens = itens.filter(produto__fabrica_id=fabrica_id)

    if usuario_id:
        pedidos = pedidos.filter(usuario_id=usuario_id)
        itens = itens.filter(pedido__usuario_id=usuario_id)

    # PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="relatorio_pedidos.pdf"' # era inline agora: attachment
    p = canvas.Canvas(response, pagesize=A4)
    largura, altura = A4

    def cabecalho():
        p.setFillColorRGB(0.0, 0.3, 0.0)
        p.rect(0, altura - 60, largura, 60, fill=True)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(60, altura - 40, "RELATÓRIO DE PRODUTOS COM DEFEITO") # era 30 no inicio

        # Subtítulo com filtros aplicados (aparece em todas as páginas)
        p.setFillColor(colors.black)
        p.setFont("Helvetica", 9)
        subtitulo = []

        if data_inicio and data_fim:
            subtitulo.append(f"Período: {datetime.strptime(data_inicio, '%Y-%m-%d').strftime('%d/%m/%Y')} a {datetime.strptime(data_fim, '%Y-%m-%d').strftime('%d/%m/%Y')}")
        if empresa_id:
            subtitulo.append(f"Empresa: {Loja.objects.get(id=empresa_id).razaosocial}")
        if marca_id:
            subtitulo.append(f"Marca: {Marca.objects.get(id=marca_id).nome_marca}")
        if fabrica_id:
            subtitulo.append(f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial}")
        if usuario_id:
            subtitulo.append(f"Usuário: {User.objects.get(id=usuario_id).username}")

        p.drawString(25, altura - 75, " | ".join(subtitulo) if subtitulo else "Filtro: -> Todos os registros")
        p.line(30, altura - 80, largura - 30, altura - 80)


    def cabecalho_anterior():
        p.setFillColorRGB(0.0, 0.3, 0.0)
        p.rect(0, altura - 60, largura, 60, fill=True) # era: 60 e 60
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(60, altura - 40, "RELATÓRIO DE PRODUTOS COM DEFEITO") 
        p.setFillColor(colors.black)
        p.setFont("Helvetica", 9)
        p.drawString(30, altura - 75, f"Emitido em: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        p.line(30, altura - 80, largura - 30, altura - 80)

    def rodape():
        p.setFont("Helvetica", 8)
        p.drawString(30, 30, f"Página {p.getPageNumber()}")

    def tabela(itens_pagina, y):
        # Cabeçalho da tabela
        p.setFont("Helvetica-Bold", 9)
        p.setFillColorRGB(0.0, 0.4, 0.0)
        p.rect(30, y, largura - 60, 20, fill=True)
        p.setFillColor(colors.white)
        p.drawString(35, y + 5, "Pedido")
        p.drawString(85, y + 5, "Data")
        p.drawString(130, y + 5, "Código")
        p.drawString(185, y + 5, "Descrição")

        # Cor tamanho novo
        p.drawString(315, y + 5, "Cor/Tamanho")
        #p.drawString(350, y + 5, "Tamanho")


        #p.drawString(285, y + 5, "Marca")
        #p.drawString(355, y + 5, "Fábrica")

        p.drawRightString(425, y + 5, "Qtd") 
        p.drawRightString(485, y + 5, "Preço")
        p.drawRightString(550, y + 5, "Subtotal")

        # Itens
        p.setFont("Helvetica", 9)
        p.setFillColor(colors.black)
        y -= 20
        total_pagina = 0

        for item in itens_pagina:
            if y < 100:  # Quebra de página
                rodape()
                p.showPage()
                cabecalho()
                y = altura - 100
                p.setFont("Helvetica", 9)

            p.drawString(35, y, str(item.pedido.numero))  # Número do pedido, estava id
            p.drawString(75, y, item.pedido.data_lancamento.strftime("%d/%m/%Y")) # era 85
            p.drawString(135, y, item.produto.codprod[:6])
            p.drawString(184, y, item.produto.descricao[:20]) # era 150

            # cor e tamamho novo
            p.drawString(315, y, item.produto.cor.nome_cor[:10] + "/" + item.produto.tamanho.tamanho[:3])
           # p.drawString(350, y, item.produto.tamanho.tamanho[:3])

            #p.drawString(285, y, item.produto.marca.nome_marca)
            #p.drawString(355, y, item.produto.fabrica.nomefantasia[:12]) # era 15

            p.drawRightString(425, y, f"{item.quantidade:.2f}")
            p.drawRightString(485, y, f"{item.preco:.2f}")
            p.drawRightString(550, y, f"{item.subtotal:.2f}")

            total_pagina += item.subtotal
            y -= 15

        # Total da página
        p.setFont("Helvetica-Bold", 9)
        p.drawString(2, y, '--')
        p.drawRightString(550, y, f"Total Pág: {total_pagina:.2f}")
        return total_pagina
    

    cabecalho()
    y = altura - 100
    total_geral = 0
    pagina = []
    count = 0

    for item in itens:
        pagina.append(item)
        count += 1
        if count == 42:  # Máximo de 25 linhas por página
            total_geral += tabela(pagina, y)
            rodape()
            p.showPage()
            cabecalho()
            pagina = []
            count = 0
            y = altura - 100

    if pagina:
        total_geral += tabela(pagina, y)

    # Total geral final
    p.setFont("Helvetica-Bold", 10)
    p.drawRightString(largura - 40, 60, f"TOTAL GERAL: {total_geral:.2f}")

    rodape()
    p.showPage()
    p.save()
    return response
