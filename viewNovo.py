from django.shortcuts import render
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime
from .models import PedidoCompra, ItemPedido, Empresa, Marca, Fabrica
from django.contrib.auth.models import User

def relatorio_pedidos_pdf(request):
    # Filtros
    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")
    empresa_id = request.GET.get("empresa")
    marca_id = request.GET.get("marca")
    fabrica_id = request.GET.get("fabrica")
    usuario_id = request.GET.get("usuario")

    pedidos = PedidoCompra.objects.all().select_related("empresa", "usuario")
    if data_inicio and data_fim:
        pedidos = pedidos.filter(data__date__range=[data_inicio, data_fim])
    if empresa_id:
        pedidos = pedidos.filter(empresa_id=empresa_id)
    if usuario_id:
        pedidos = pedidos.filter(usuario_id=usuario_id)
    if marca_id:
        pedidos = pedidos.filter(itens__produto__marca_id=marca_id)
    if fabrica_id:
        pedidos = pedidos.filter(itens__produto__fabrica_id=fabrica_id)

    itens = ItemPedido.objects.filter(pedido__in=pedidos).select_related(
        "produto", "pedido", "pedido__empresa"
    )

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "inline; filename=relatorio_pedidos.pdf"

    p = canvas.Canvas(response, pagesize=A4)
    largura, altura = A4
    y = altura - 100
    total_geral = 0
    pagina_total = 0
    num_pagina = 1

    def cabecalho():
        p.setFillColorRGB(0.0, 0.3, 0.0)
        p.rect(0, altura - 60, largura, 60, fill=True)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(30, altura - 40, "RELATÓRIO DE ITENS DE PEDIDOS")

        # Subtítulo com filtros aplicados
        p.setFillColor(colors.black)
        p.setFont("Helvetica", 9)
        subtitulo = []
        if data_inicio and data_fim:
            subtitulo.append(
                f"Período: {datetime.strptime(data_inicio, '%Y-%m-%d').strftime('%d/%m/%Y')} a {datetime.strptime(data_fim, '%Y-%m-%d').strftime('%d/%m/%Y')}"
            )
        if empresa_id:
            subtitulo.append(f"Empresa: {Empresa.objects.get(id=empresa_id).nome}")
        if marca_id:
            subtitulo.append(f"Marca: {Marca.objects.get(id=marca_id).nome_marca}")
        if fabrica_id:
            subtitulo.append(
                f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial}"
            )
        if usuario_id:
            subtitulo.append(f"Usuário: {User.objects.get(id=usuario_id).username}")

        p.drawString(30, altura - 75, " | ".join(subtitulo) if subtitulo else "Todos os registros")
        p.line(30, altura - 80, largura - 30, altura - 80)

        # Cabeçalho da tabela
        p.setFont("Helvetica-Bold", 10)
        p.drawString(30, altura - 95, "Nº Pedido")
        p.drawString(110, altura - 95, "Data")
        p.drawString(170, altura - 95, "Empresa")
        p.drawString(280, altura - 95, "Produto")
        p.drawString(420, altura - 95, "Qtd")
        p.drawString(460, altura - 95, "Preço")
        p.drawString(520, altura - 95, "Subtotal")
        p.line(30, altura - 100, largura - 30, altura - 100)

    def rodape():
        p.setFont("Helvetica-Oblique", 8)
        p.setFillColor(colors.grey)
        p.drawString(30, 25, f"Página {num_pagina}")
        p.drawRightString(largura - 30, 25, f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')} por {request.user.username}")

    cabecalho()
    p.setFont("Helvetica", 9)

    for idx, item in enumerate(itens, 1):
        if y < 120:  # Quebra de página
            # Linha final antes de quebrar
            p.line(30, y - 5, largura - 30, y - 5)
            p.setFont("Helvetica-Bold", 9)
            p.drawString(400, y - 15, f"Subtotal página: R$ {pagina_total:,.2f}")
            rodape()
            p.showPage()
            num_pagina += 1
            y = altura - 100
            cabecalho()
            p.setFont("Helvetica", 9)
            pagina_total = 0

        subtotal = item.quantidade * float(item.preco)
        pagina_total += subtotal
        total_geral += subtotal

        p.drawString(30, y, str(item.pedido.id))
        p.drawString(110, y, item.pedido.data.strftime("%d/%m/%Y"))
        p.drawString(170, y, item.pedido.empresa.nome[:15])
        p.drawString(280, y, item.produto.descricao[:20])
        p.drawRightString(450, y, f"{item.quantidade}")
        p.drawRightString(510, y, f"{item.preco:,.2f}")
        p.drawRightString(570, y, f"{subtotal:,.2f}")
        y -= 15

        # Linha final após último item da página (ou fim da listagem)
        if idx == len(itens):
            p.line(30, y - 5, largura - 30, y - 5)
            p.setFont("Helvetica-Bold", 9)
            p.drawString(400, y - 15, f"Subtotal página: R$ {pagina_total:,.2f}")
            y -= 25

    # Linha dupla antes do total geral
    p.line(30, y, largura - 30, y)
    p.line(30, y - 2, largura - 30, y - 2)

    # Total geral
    p.setFont("Helvetica-Bold", 10)
    p.drawRightString(largura - 30, y - 15, f"TOTAL GERAL: R$ {total_geral:,.2f}")

    rodape()
    p.showPage()
    p.save()
    return response
