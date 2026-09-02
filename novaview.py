

from django.shortcuts import render
from django.http import HttpResponse
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from django.contrib.auth.models import User
from datetime import datetime
from .models import PedidoCompra, ItemPedido, Loja, Marca, Fabrica
from django.db.models import Sum, F


def relatorio_pedidos_pdf(request):
    empresa_id = request.GET.get("empresa")
    marca_id = request.GET.get("marca")
    fabrica_id = request.GET.get("fabrica")
    usuario_id = request.GET.get("usuario")
    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")

    pedidos = PedidoCompra.objects.all()

    # Filtros
    if empresa_id and empresa_id != "todos":
        pedidos = pedidos.filter(empresa_id=empresa_id)
    if usuario_id and usuario_id != "todos":
        pedidos = pedidos.filter(usuario_id=usuario_id)
    if data_inicio and data_fim:
        try:
            data_inicio = datetime.strptime(data_inicio, "%Y-%m-%d")
            data_fim = datetime.strptime(data_fim, "%Y-%m-%d")
            pedidos = pedidos.filter(data__date__range=[data_inicio, data_fim])
        except Exception:
            pass

    itens = ItemPedido.objects.filter(pedido__in=pedidos).select_related(
        "pedido", "produto__marca", "produto__fabrica"
    )

    if marca_id and marca_id != "todos":
        itens = itens.filter(produto__marca_id=marca_id)
    if fabrica_id and fabrica_id != "todos":
        itens = itens.filter(produto__fabrica_id=fabrica_id)

    if not itens.exists():
        return render(request, "relatorio_vazio.html")

    # Gerar PDF
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "inline; filename=relatorio_pedidos.pdf"

    p = canvas.Canvas(response, pagesize=landscape(A4))
    largura, altura = landscape(A4)
    linha_inicial = altura - 120

    # Fonte menor e mais ajustada
    p.setFont("Helvetica", 8)

    # Cabeçalho com fundo verde
    p.setFillColorRGB(0.0, 0.3, 0.0)
    p.rect(0, altura - 60, largura, 60, fill=True)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, altura - 40, "RELATÓRIO DE ITENS DE PEDIDO")
    p.setFillColor(colors.black)
    p.setFont("Helvetica", 8)

    # Filtros selecionados
    y_filtro = altura - 80
    p.drawString(2 * cm, y_filtro, f"Empresa: {Loja.objects.get(id=empresa_id).razaosocial if empresa_id and empresa_id != 'todos' else 'Todas'}")
    p.drawString(10 * cm, y_filtro, f"Marca: {Marca.objects.get(id=marca_id).nome_marca if marca_id and marca_id != 'todos' else 'Todas'}")
    p.drawString(18 * cm, y_filtro, f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial if fabrica_id and fabrica_id != 'todos' else 'Todas'}")
    p.drawString(2 * cm, y_filtro - 12, f"Usuário: {User.objects.get(id=usuario_id).username if usuario_id and usuario_id != 'todos' else 'Todos'}")
    if data_inicio and data_fim:
        p.drawString(10 * cm, y_filtro - 12, f"Período: {data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')}")

    # Cabeçalho de colunas
    y = linha_inicial
    p.setFillColor(colors.HexColor("#004d26"))
    p.rect(1.5 * cm, y, largura - 3 * cm, 14, fill=True)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 8)
    p.drawString(2 * cm, y + 3, "Nº Pedido")
    p.drawString(4 * cm, y + 3, "Data")
    p.drawString(6 * cm, y + 3, "Produto")
    p.drawString(12 * cm, y + 3, "Fábrica")
    p.drawString(16 * cm, y + 3, "Marca")
    p.drawString(19 * cm, y + 3, "Qtd")
    p.drawString(21 * cm, y + 3, "Preço")
    p.drawString(23 * cm, y + 3, "Subtotal")
    y -= 18
    p.setFillColor(colors.black)
    p.setFont("Helvetica", 7)

    total_geral_qtd = 0
    total_geral_valor = 0
    total_pagina_qtd = 0
    total_pagina_valor = 0
    contador = 0

    for item in itens:
        if y < 60:  # nova página
            # Totais da página
            p.setFont("Helvetica-Bold", 8)
            p.line(1.5 * cm, y + 5, largura - 1.5 * cm, y + 5)
            p.drawString(18 * cm, y - 5, f"Total pág. Qtd: {total_pagina_qtd}")
            p.drawString(21 * cm, y - 5, f"Total pág. R$: {total_pagina_valor:,.2f}")
            p.showPage()
            p.setFont("Helvetica", 7)
            y = altura - 100
            total_pagina_qtd = 0
            total_pagina_valor = 0

        p.drawString(2 * cm, y, str(item.pedido.numero))
        p.drawString(4 * cm, y, item.pedido.data.strftime("%d/%m/%Y"))
        p.drawString(6 * cm, y, item.produto.descricao[:28])
        p.drawString(12 * cm, y, item.produto.fabrica.razaosocial[:20])
        p.drawString(16 * cm, y, item.produto.marca.nome_marca[:15])
        p.drawRightString(20 * cm, y, f"{item.quantidade}")
        p.drawRightString(22 * cm, y, f"{item.preco:.2f}")
        p.drawRightString(25 * cm, y, f"{item.subtotal():.2f}")
        y -= 12

        total_geral_qtd += item.quantidade
        total_geral_valor += item.subtotal()
        total_pagina_qtd += item.quantidade
        total_pagina_valor += item.subtotal()
        contador += 1

    # Totais da última página
    p.setFont("Helvetica-Bold", 8)
    p.line(1.5 * cm, y + 5, largura - 1.5 * cm, y + 5)
    p.drawString(18 * cm, y - 5, f"Total pág. Qtd: {total_pagina_qtd}")
    p.drawString(21 * cm, y - 5, f"Total pág. R$: {total_pagina_valor:,.2f}")

    # Total geral
    p.setFont("Helvetica-Bold", 9)
    p.setFillColor(colors.HexColor("#004d26"))
    p.rect(1.5 * cm, y - 30, largura - 3 * cm, 16, fill=True)
    p.setFillColor(colors.white)
    p.drawString(18 * cm, y - 25, f"Total Geral Qtd: {total_geral_qtd}")
    p.drawString(21 * cm, y - 25, f"Total Geral R$: {total_geral_valor:,.2f}")

    # Rodapé
    p.setFont("Helvetica", 7)
    p.setFillColor(colors.black)
    p.drawString(2 * cm, 20, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')} por {request.user.username}")
    p.drawRightString(largura - 2 * cm, 20, f"Página {p.getPageNumber()}")

    p.save()
    return response

