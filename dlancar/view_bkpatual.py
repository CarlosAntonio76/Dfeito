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
from django.shortcuts import render
from django.http import HttpResponse
from django.utils.dateparse import parse_date
from django.contrib.auth.models import User
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime, timedelta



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


from django.shortcuts import render
from django.http import HttpResponse
from django.utils.dateparse import parse_date
from django.contrib.auth.models import User
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime, timedelta


def relatorio_defeitos(request):
    raw_inicio = request.GET.get("data_inicio", "")
    raw_fim = request.GET.get("data_fim", "")
    empresa_id = request.GET.get("empresa", "")
    marca_id = request.GET.get("marca", "")
    fabrica_id = request.GET.get("fabrica", "")
    usuario_id = request.GET.get("usuario", "")
    cor_id = request.GET.get("cor", "")
    tamanho_id = request.GET.get("tamanho", "")
    status_item_id = request.GET.get("status", "")

    pedidos_qs = Defeito.objects.select_related("empresa", "usuario").all()

    #itens_qs = PedidoItem.objects.filter(pedido__in=pedidos_qs).select_related(
    #    "pedido", "produto", "pedido__empresa", "produto__marca", "produto__fabrica", "produto__cor", "produto__tamanho"
    #    ).order_by("pedido__data_lancamento", "pedido__id")

    
    data_inicio = parse_date(raw_inicio) if raw_inicio else None
    data_fim = parse_date(raw_fim) if raw_fim else None

    if data_inicio:
        pedidos_qs = pedidos_qs.filter(data_lancamento__gte=datetime.combine(data_inicio, datetime.min.time()))
    if data_fim:
        pedidos_qs = pedidos_qs.filter(data_lancamento__lte=datetime.combine(data_fim, datetime.max.time()) - timedelta(microseconds=1))

    if empresa_id:
        pedidos_qs = pedidos_qs.filter(empresa_id=empresa_id)
    if usuario_id:
        pedidos_qs = pedidos_qs.filter(usuario_id=usuario_id)
    
    #if status_item_id:
    #    itens_qs = itens_qs.filter(status=status_item_id)

    itens_qs = PedidoItem.objects.filter(pedido__in=pedidos_qs).select_related(
        "pedido", "produto", "pedido__empresa", "produto__marca", "produto__fabrica", "produto__cor", "produto__tamanho"
    ).order_by("pedido__data_lancamento", "pedido__id")

    if marca_id:
        itens_qs = itens_qs.filter(produto__marca_id=marca_id)
    if fabrica_id:
        itens_qs = itens_qs.filter(produto__fabrica_id=fabrica_id)
    if cor_id:
        itens_qs = itens_qs.filter(produto__cor_id=cor_id)
    if tamanho_id:
        itens_qs = itens_qs.filter(produto__tamanho_id=tamanho_id)
    
    if status_item_id:
        itens_qs = itens_qs.filter(status=status_item_id)

    # depois de aplicar todos os filtros (empresa, marca, fábrica, datas etc.)
    if not itens_qs.exists():
        messages.warning(request, "Nenhum registro encontrado para os filtros informados.")
        return redirect("dlancar:relatorio_filtro")


    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="relatorio_itens_pedidos.pdf"'
    p = canvas.Canvas(response, pagesize=A4)
    largura, altura = A4


    # Gera mensagem que nao existe registro dentro do PDF
    #if not itens_qs.exists():
    #    p.setFont("Helvetica-Bold", 14)
    #    p.drawString(40, altura - 120, "Relatório de Itens de Pedidos")
    #    p.setFont("Helvetica", 11)
    #    p.drawString(40, altura - 150, "Nenhum item encontrado para os filtros selecionados.")
    #    p.showPage()
    #   p.save()
    #    return response

    
    # --- Texto dos filtros --- #
    def obter_texto_filtros():
        parts = []
        if data_inicio or data_fim:
            di = data_inicio.strftime("%d/%m/%Y") if data_inicio else "--/--/----"
            df = data_fim.strftime("%d/%m/%Y") if data_fim else "--/--/----"
            parts.append(f"Período: {di} a {df}")
        if empresa_id:
            try:
                parts.append(f"Empresa: {Loja.objects.get(id=empresa_id).razaosocial}")
            except Loja.DoesNotExist:
                pass
        if marca_id:
            try:
                parts.append(f"Marca: {Marca.objects.get(id=marca_id).nome_marca}")
            except Marca.DoesNotExist:
                pass
        if fabrica_id:
            try:
                parts.append(f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial}")
            except Fabrica.DoesNotExist:
                pass
        if usuario_id:
            try:
                parts.append(f"Usuário: {User.objects.get(id=usuario_id).username}")
            except User.DoesNotExist:
                pass
        if cor_id:
            try:
                parts.append(f"Cor: {Cores.objects.get(id=cor_id).nome_cor}")
            except Cores.DoesNotExist:
                pass
        if tamanho_id:
            try:
                parts.append(f"Tamanho: {Tamanho.objects.get(id=tamanho_id).tamanho}")
            except Tamanho.DoesNotExist:
                pass
        return " | ".join(parts) if parts else "Todos os registros"
    
    filtros_texto = obter_texto_filtros()

    # --- Cabeçalho ---
    def cabecalho():
        p.setFillColorRGB(0.0, 0.35, 0.06)
        p.rect(0, altura - 60, largura, 60, fill=True, stroke=False) # largura era 60
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(40, altura - 40, "RELATÓRIO DE PRODUTOS COM DEFEITO")
        p.setFont("Helvetica", 9)
        p.setFillColor(colors.black)

        p.drawString(6, altura - 74, filtros_texto) # Filtros selecionados -  40,74
        
        p.line(40, altura - 80, largura - 12, altura - 80) # largura - 20
        head_y = altura - 98
        p.setFont("Helvetica-Bold", 9)
        p.setFillColorRGB(0.0, 0.35, 0.06)
        p.rect(40, head_y - 4, largura - 60, 18, fill=True, stroke=False) # largura era - 80
        p.setFillColor(colors.white)
        p.drawString(45, head_y + 2, "Nº Pedido")
        p.drawString(95, head_y + 2, "Data")
        p.drawString(150, head_y + 2, "Empresa")
        p.drawString(260, head_y + 2, "Produto")

        p.drawString(380, head_y + 2, "Cor/Tamanho")

        #p.drawString(390, head_y + 2, "Marca")
        #p.drawString(450, head_y + 2, "Fábrica")
               
        p.drawRightString(496, head_y + 2, "Qtd")
        p.drawRightString(570, head_y + 2, "Preço")
        p.drawRightString(635, head_y + 2, "Subtotal")
        return head_y - 14  # ajuste aqui, altura inicial das linhas

    def rodape(num_pagina):
        p.setFont("Helvetica-Oblique", 8)
        p.setFillColor(colors.grey)
        p.drawString(40, 25, f"Página {num_pagina}")
        usuario_nome = request.user.first_name if request.user.is_authenticated else "—"
        p.drawRightString(largura - 40, 25, f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')} por: {usuario_nome}")

    # --- Loop de itens ---
    y = cabecalho()
    linhas_por_pagina = 28
    linha_atual = 0
    total_valor_geral = 0
    total_qtd_geral = 0
    subtotal_valor_pagina = 0
    subtotal_qtd_pagina = 0
    pagina = 1
    p.setFont("Helvetica", 8)

    for item in itens_qs:
        subtotal_item = float(item.quantidade) * float(item.preco)
        qtd_item = float(item.quantidade)

        # quebra de página
        if linha_atual >= linhas_por_pagina or y < 60:
            p.setStrokeColor(colors.grey)
            p.line(40, y - 4, largura - 40, y - 4)
            p.setFont("Helvetica-Bold", 9)
            p.drawRightString(largura - 180, y - 18, f"Qtd pág: {subtotal_qtd_pagina:.2f}")
            p.drawRightString(largura - 40, y - 18, f"Subtotal pág: R$ {subtotal_valor_pagina:,.2f}")
            rodape(pagina)
            p.showPage()
            pagina += 1
            y = cabecalho()
            linha_atual = 0
            subtotal_valor_pagina = 0
            subtotal_qtd_pagina = 0
            p.setFont("Helvetica", 8)

        # conteúdo
        p.setFillColor(colors.black)
        p.drawString(45, y, str(item.pedido.numero))
        p.drawString(95, y, item.pedido.data_lancamento.strftime("%d/%m/%Y"))
        p.drawString(150, y, (item.pedido.empresa.razaosocial if item.pedido.empresa else "")[:18])
        p.drawString(260, y, (item.produto.descricao if item.produto else "")[:22])

        p.drawString(380, y, item.produto.cor.nome_cor[:10] + "/" + item.produto.tamanho.tamanho[:3])

        #p.drawString(390, y, getattr(item.produto.marca, "nome_marca", "")[:12])
        #p.drawString(450, y, getattr(item.produto.fabrica, "razaosocial", "")[:12])
        
        p.drawRightString(496, y, f"{qtd_item:.2f}".replace(".", ","))
        p.drawRightString(575, y, f"{float(item.preco):.2f}".replace(".", ","))
        p.drawRightString(640, y, f"{subtotal_item:.2f}".replace(".", ","))

        subtotal_valor_pagina += subtotal_item
        subtotal_qtd_pagina += qtd_item
        total_valor_geral += subtotal_item
        total_qtd_geral += qtd_item

        y -= 15  # <<< aqui estava o problema — define espaçamento real entre linhas era 14
        linha_atual += 1

    # --- Totais finais ---
    p.setStrokeColor(colors.grey)
    p.line(40, y - 4, largura - 20, y - 4)
    p.setFont("Helvetica-Bold", 9)
    p.drawRightString(largura - 100, y - 18, f"SubTotais: {subtotal_qtd_pagina:.2f}")
    p.drawRightString(largura - 20, y - 18, f"R$ {subtotal_valor_pagina:,.2f}") # largura era 40

    y_final = y - 36
    p.line(40, y_final + 10, largura - 20, y_final + 10)
    p.line(40, y_final + 8, largura - 20, y_final + 8)

    p.setFont("Helvetica-Bold", 10)
    p.drawRightString(largura - 100, y_final - 4, f"Total Geral: {total_qtd_geral:.2f}")
    p.drawRightString(largura - 20, y_final - 4, f"R$ {total_valor_geral:,.2f}") # Largura era 40

    rodape(pagina)
    p.showPage()
    p.save()
    return response

