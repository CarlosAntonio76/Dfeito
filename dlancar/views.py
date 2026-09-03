import json
import logging
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dcores.models import Cores
from dloja.models import Loja
from dlancar.models import Defeito, PedidoItem, EnvioFabrica
from dtamanhos.models import Tamanho
from dproduto.models import Produtos
from dmotivo.models import MotivoDefeito
from django.contrib.auth.models import User
from dauth.models import User
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.http.response import HttpResponseRedirect

#from django.urls import reverse
#from django.views.generic import CreateView

from django.forms import inlineformset_factory

from django.db import transaction
from django.db.models import Count, Sum
from django.http import JsonResponse

from .forms import PedidoForm, PedidoItemForm, PedidoItemFormSet
from decimal import Decimal
from django.utils import timezone
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
#from datetime import datetime, time
from django.db.models import Q
from django.utils.dateparse import parse_date
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from datetime import datetime, time as dtime


#### Para relatorio em PDF reportlab ####
from django.contrib.auth.models import User
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime, timedelta
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import landscape, A4
from io import BytesIO
from django.http import FileResponse



@login_required(login_url='logar')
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


##########################################
@login_required(login_url='logar')
def criar_pedido(request):
    if request.method == "POST":
        post_data = request.POST.copy()
        for key, value in post_data.items():
            if key.startswith("itens-") and key.endswith("preco"):
                post_data[key] = value.replace(",", ".")

        form = PedidoForm(post_data)
        
        # Superusuário escolhe qualquer loja no cabeçalho
        if not request.user.is_superuser:
            form.fields['empresa'].queryset = Loja.objects.filter(usuarios=request.user.profile).distinct()
        else:
            form.fields['empresa'].queryset = Loja.objects.all()

        formset = PedidoItemFormSet(post_data, prefix="itens")

        # VALIDAÇÃO DOS PRODUTOS NO POST
        for f in formset.forms:
            if request.user.is_superuser:
                # Carlos (Superusuário) aprova qualquer produto do banco de dados geral
                f.fields['produto'].queryset = Produtos.objects.all()
            else:
                profile = getattr(request.user, 'profile', None)
                lojas_usuario = profile.empresas.all() if profile else None
                if lojas_usuario and lojas_usuario.exists():
                    f.fields['produto'].queryset = Produtos.objects.filter(empresa__in=lojas_usuario)
                else:
                    f.fields['produto'].queryset = Produtos.objects.none()

        # Mostra erros se houver no Debug
        print("----- DEBUG CRIAR PEDIDO -----")
        print("Form válido?", form.is_valid())
        print("Formset válido?", formset.is_valid())

        if form.is_valid() and formset.is_valid():
            pedido = form.save(commit=False)
            pedido.usuario = request.user
            pedido.data_lancamento = timezone.now()
            pedido.save()

            formset.instance = pedido
            formset.save()

            messages.success(request, "Pedido salvo com sucesso!")
            return redirect("dlancar:pedido_detalhe", pk=pedido.pk)
            #return redirect("dlancar:registrar_envio_fabrica")

        else:
            messages.error(request, "Corrija os erros antes de salvar.")

    else:
        form = PedidoForm()
        data_hoje = timezone.localtime(timezone.now()).strftime('%d/%m/%Y %H:%M:%S')
        form.fields['data_lancamento'].widget.attrs['value'] = data_hoje

        if not request.user.is_superuser:
            form.fields['empresa'].queryset = Loja.objects.filter(usuarios=request.user.profile).distinct()
        else:
            form.fields['empresa'].queryset = Loja.objects.all()

        formset = PedidoItemFormSet(prefix="itens")

        # TRAVA DE SEGURANÇA DOS PRODUTOS NO CARREGAMENTO (GET)
        for f in formset.forms:
            if request.user.is_superuser:
                f.fields['produto'].queryset = Produtos.objects.all()
            else:
                profile = getattr(request.user, 'profile', None)
                lojas_usuario = profile.empresas.all() if profile else None
                if lojas_usuario and lojas_usuario.exists():
                    f.fields['produto'].queryset = Produtos.objects.filter(empresa__in=lojas_usuario)
                else:
                    f.fields['produto'].queryset = Produtos.objects.none()

    return render(request, "criar_pedido.html", {"form": form, "formset": formset, "motivos": MotivoDefeito.objects.all()})

# 30/06/2026 backup
@login_required(login_url='logar')
def criar_pedido_backup_(request):
    if request.method == "POST":
        form = PedidoForm(request.POST) 
        form.fields['empresa'].queryset = Loja.objects.filter(usuarios=request.user.profile).distinct()
        # Corrige campos com vírgula no preço
        post_data = request.POST.copy()
        for key, value in post_data.items():
            if key.startswith("itens-") and key.endswith("preco"):
                post_data[key] = value.replace(",", ".")

        # ✅ Aqui adiciona o prefixo "itens"
        form = PedidoForm(post_data)
        formset = PedidoItemFormSet(post_data, prefix="itens")

        # Mostra erros se houver 27/06/2026 
        #print("==== DEBUG CRIAR PEDIDO ====")
        #print("POST:", post_data)
        #print("Form válido?", form.is_valid())
        #print("Formset válido?", formset.is_valid())
        #print("Erros form:", form.errors)
        #print("Erros formset:", formset.errors)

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

    else:
        #form = PedidoForm(initial={"data_lancamento": timezone.now()})
        #formset = PedidoItemFormSet(prefix="itens")  # ✅ prefixo aqui também
        form = PedidoForm()
        form.fields['empresa'].queryset = Loja.objects.filter(usuarios=request.user.profile).distinct()
        formset = PedidoItemFormSet()
    
    return render(
        request,
        "criar_pedido.html",
        {
            "form": form,
            "formset": formset,
            #"produtos": Produtos.objects.all(),
            #"produtos": Produtos.objects.filter(usuario=request.user).select_related('fabrica'),
                
            "motivos": MotivoDefeito.objects.all(),
            #"empresas": Loja.objects.filter(usuarios=request.user.profile).distinct(),
            #"empresas": Loja.objects.all(),
        },
    )


##########################################

logger = logging.getLogger(__name__)

def buscar_produtos_ajax_(request):
    termo = request.GET.get('q', '').strip()
    empresa_id = request.GET.get('empresa_id', '').strip()
    
    # BLOQUEIO: Se nenhuma empresa foi selecionada (campo vazio), não traz nenhum produto
    if not empresa_id or empresa_id == "" or empresa_id == "---------":
        return JsonResponse({'results': []})

    # BLOQUEIO: Se nenhuma empresa foi selecionada (campo vazio), não traz nenhum produto
    # EXCEÇÃO ADMIN: Se for superusuário, permitimos buscar sem empresa caso o topo esteja em branco
    
    #if not request.user.is_superuser:
    #    if not empresa_id or empresa_id == "" or empresa_id == "---------":
    #        return JsonResponse({'results': []})

    # ==============================================================================
    # FILTRO BASE DE SEGURANÇA SEPARADO POR NÍVEL DE ACESSO
    # ==============================================================================
    if request.user.is_superuser:
        # Se o Carlos (Superusuário) escolheu uma empresa no topo, filtra por ela, senão traz tudo geral
        if empresa_id and empresa_id != "---------":
            queryset = Produtos.objects.filter(empresa_id=empresa_id)
        else:
            queryset = Produtos.objects.all()
    else:
        # Usuário comum: Continua com a sua regra estrita original (apenas os dele daquela empresa)
        queryset = Produtos.objects.filter(usuario=request.user, empresa_id=empresa_id)

    # 1. SE NÃO DIGITOU NADA: Traz os 15 mais recentes daquele escopo
    if not termo:
        produtos = queryset.order_by('-id')[:100]
    # 2. SE DIGITOU: Faz a busca por texto ou código dentro daquele escopo
    else:
        produtos = queryset.filter(
            Q(descricao__icontains=termo) | Q(codprod__icontains=termo)
        ).select_related('fabrica')[:100]

    dados = []
    for p in produtos:
        # Mantém exatamente a sua lógica de tratamento de preço e texto do print
        preco_venda = str(p.precov) if p.precov else "0.00"
        
        texto_exibicao = f"{p.codprod} - {p.descricao}" if p.codprod else p.descricao
        
        dados.append({
            'id': p.id,
            'text': texto_exibicao,
            'preco': preco_venda
        })

    return JsonResponse({'results': dados})



# Detalha o lançamento dos defeitos #
@login_required(login_url='logar')
def pedido_detalhe(request, pk):
    pedido = get_object_or_404(Defeito, pk=pk)
    total = sum(item.subtotal for item in pedido.itens.all())  # agora sem sum(item.subtotal() ()
    return render(request, "pedido_detalhe.html", {"pedido": pedido, "total": total})


# view para teste novo 2
# views.py
@login_required(login_url='logar')
def criar_motivo_ajax(request):
    """Cria um motivo via AJAX e retorna JSON com id e nome"""
    if request.method == "POST":
        motivo_texto = request.POST.get("motivo", "").strip()
        if not motivo_texto:
            return JsonResponse({"success": False, "error": "Motivo não pode ser vazio."}, status=400)

        try:
            motivo, created = MotivoDefeito.objects.get_or_create(motivo=motivo_texto)
            return JsonResponse({
                "success": True,
                "motivo": {"id": motivo.id, "motivo": motivo.motivo}
            })
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "Método inválido."}, status=405)



############################################
@login_required(login_url='logar')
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


#### Relatório dos defeitos em PDF - Filtros ####
@login_required(login_url='logar')
def relatorio_filtro_view(request):
    context = {
        "empresas": Loja.objects.all(),
        "marcas": Marca.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "usuarios": User.objects.all(),
        "cores": Cores.objects.all(),
        "tamanho": Tamanho.objects.all(),
        "motivos": MotivoDefeito.objects.all(),
        "status_item": PedidoItem.CHOICE_STATUS,

    }
    return render(request, "relatorio_itens_filtro.html", context)


# Se não tiver dados no banco de dados #
@login_required(login_url='logar')
def relatorio_vazio_view(request):
    return render(request, "relatorio_vazio.html")



# Gera relatório dos defeitos em PDF #
@login_required(login_url='logar')
def relatorio_defeitos(request):
    # Filtros recebidos via GET
    empresa_id = request.GET.get("empresa")
    marca_id = request.GET.get("marca")
    fabrica_id = request.GET.get("fabrica")
    usuario_id = request.GET.get("usuario")
    data_inicio = request.GET.get("data_inicio")
    data_fim = request.GET.get("data_fim")
    marca_id = request.GET.get("marca")
    status_id = request.GET.get("status")
    
    # Novo 13/06/2026
    if status_id == "NA":
        descricao_status = "Na Loja"
    elif status_id == "BX":
        descricao_status = "Baixado"
    elif status_id == "EV":
        descricao_status = "Enviado"
    else:
        descricao_status = "Todos"

    pedidos = Defeito.objects.all().select_related("empresa", "usuario").prefetch_related("itens__produto")

    # Aplicar filtros
    if empresa_id and empresa_id != "todos":
        pedidos = pedidos.filter(empresa_id=empresa_id)
    if usuario_id and usuario_id != "todos":
        pedidos = pedidos.filter(usuario_id=usuario_id)
   

    # robustecer filtro por data (substituir o bloco antigo)
    if data_inicio and data_fim:
        try:
            # garante remoção de espaços e parse correto
            di = datetime.strptime(data_inicio.strip(), "%Y-%m-%d").date()
            df = datetime.strptime(data_fim.strip(), "%Y-%m-%d").date()

            # início do dia e fim do dia
            start = datetime.combine(di, dtime.min)
            end = datetime.combine(df, dtime.max)

            # aplica no queryset de pedidos (ou em itens usando pedido__data__range)
            pedidos = pedidos.filter(data_lancamento__range=[start, end])
        except ValueError:
        # se a string vier inválida, ignora o filtro (não interrompe)
            pass

   
    # Itens relacionados
    itens = PedidoItem.objects.filter(pedido__in=pedidos).select_related("produto", "pedido", "produto__marca", "produto__fabrica").order_by('-produto__codprod')

    if status_id and status_id != "todos":
       itens = itens.filter(status=status_id)

    if marca_id and marca_id != "todos":
        itens = itens.filter(produto__marca_id=marca_id)
    if fabrica_id and fabrica_id != "todos":
        itens = itens.filter(produto__fabrica_id=fabrica_id)

    if not itens.exists():
        return render(request, "relatorio_vazio.html")

    # === GERAÇÃO DO PDF ===
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "inline; filename=relatorio_pedidos.pdf"
    p = canvas.Canvas(response, pagesize=A4)
    largura, altura = A4

    # Configurações gerais
    fonte_padrao = "Helvetica"
    p.setFont(fonte_padrao, 9) # era 9
    margem_esq = 40
    margem_topo = altura - 80
    linha_altura = 14

    # Definir coordenadas horizontais das colunas
    col_numero = margem_esq
    col_data = col_numero + 50
    col_empresa = col_numero + 2 # Novo
    col_produto = col_data + 70
    col_quant = col_produto + 160
    col_marca = col_quant + 34 # Novo
    col_fabrica = col_quant + 60
    col_preco = col_fabrica + 85
    col_subtotal = col_preco + 70

    def cabecalho():
        """Desenha o cabeçalho verde com título"""
        p.setFillColorRGB(0.0, 0.4, 0.0)
        p.rect(0, altura - 65, largura, 65, fill=True, stroke=False)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(60, altura - 45, "RELATÓRIO DE PRODUTOS COM DEFEITO")
        p.setFont("Helvetica", 8)
        p.drawRightString(largura - 40, altura - 45, f"Gerado por: {request.user.first_name}")
        p.drawRightString(largura - 40, altura - 55, f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        p.setFillColor(colors.black)
        p.setFont(fonte_padrao, 9)

    def filtros():
        """Mostra os filtros informados"""
        y = altura - 86 # era 90
        periodo_str = "-"
        if data_inicio and data_fim:
            try:
                di = datetime.strptime(data_inicio, "%Y-%m-%d").strftime("%d/%m/%Y")
                df = datetime.strptime(data_fim, "%Y-%m-%d").strftime("%d/%m/%Y")
                periodo_str = f"{di} até {df}"
            except:
                periodo_str = "-"

        p.setFont("Helvetica", 8)
        p.drawString(margem_esq, y, f"Empresa: {Loja.objects.get(id=empresa_id).razaosocial if empresa_id and empresa_id != 'todos' else 'Todas'}")
        p.drawString(margem_esq, y - 12, f"Marca: {Marca.objects.get(id=marca_id).nome_marca if marca_id and marca_id != 'todos' else 'Todas'}")
        p.drawString(margem_esq, y - 24, f"Fábrica: {Fabrica.objects.get(id=fabrica_id).razaosocial if fabrica_id and fabrica_id != 'todos' else 'Todas'}")
        p.drawString(margem_esq, y - 36, f"Usuário: {User.objects.get(id=usuario_id).username if usuario_id and usuario_id != 'todos' else 'Todos'}")
        # Novo - 27/05/2026 status
        #p.drawString(margem_esq, y - 48, f"Status: {PedidoItem.objects.get(status=status_id).status if status_id and status_id != 'todos' else 'Todos'}")

        p.drawString(margem_esq, y - 48, f"Status: {descricao_status}")
        p.drawString(margem_esq, y - 60, f"Período: {periodo_str}")



    def cabecalho_tabela(y):
        """Cabeçalho da tabela"""
        p.setFont("Helvetica-Bold", 9)
        #p.drawString(col_numero, y, "Pedido")
        p.drawString(col_data + 14, y, "Data")

        p.drawString(col_empresa - 3, y, "Empresa")

        p.drawString(col_produto - 13, y, "Produto")
        p.drawRightString(col_quant - 6, y, "Qtd")

        p.drawRightString(col_marca + 6, y, "Marca")

        p.drawString(col_fabrica, y, "Fábrica")
        p.drawRightString(col_preco + 20, y, "Preço")
        p.drawRightString(col_subtotal + 20, y, "Subtotal")
        p.setFont(fonte_padrao, 9)
        p.line(margem_esq, y - 2, largura - 40, y - 2)

    # === Montagem do relatório ===
    cabecalho()
    filtros()

    y = altura - 160  # ponto inicial dos dados
    cabecalho_tabela(y)
    y -= linha_altura

    total_geral = 0
    total_qtd_geral = 0
    total_pagina = 0
    total_qtd_pagina = 0
    itens_por_pagina = 42
    count = 0

    for item in itens:
        subtotal = float(item.quantidade) * float(item.preco)
        total_geral += subtotal
        total_qtd_geral += item.quantidade
        total_pagina += subtotal
        total_qtd_pagina += item.quantidade
        count += 1

        if y < 100:  # quebra de página
            p.setFont("Helvetica-Bold", 9)
            p.line(margem_esq, y + 4, largura - 40, y + 4)
            p.drawRightString(col_subtotal + 20, y - 10, f"Subtotal pág.: R$ {total_pagina:,.2f}")
            p.drawRightString(col_quant + 50, y - 10, f"Qtd pág.: {total_qtd_pagina:,.0f}")
            p.showPage()
            cabecalho()
            filtros()
            y = altura - 160
            cabecalho_tabela(y)
            y -= linha_altura
            total_pagina = 0
            total_qtd_pagina = 0

        p.setFont(fonte_padrao, 6) # era 8 6 da para colocar marca
        #p.drawString(col_numero, y, str(item.pedido.numero))
        p.drawString(col_empresa - 3, y, item.pedido.empresa.razaosocial[:15]) # era :18


        p.drawString(col_data + 14, y, item.pedido.data_lancamento.strftime("%d/%m/%Y"))
        p.drawString(col_produto - 13, y, item.produto.codprod + "-" + item.produto.descricao[:35])
        p.drawRightString(col_quant - 6, y, f"{item.quantidade:.0f}")

        p.drawRightString(col_marca + 15, y, item.produto.marca.nome_marca[:18])

        p.drawString(col_fabrica, y, item.produto.fabrica.razaosocial[:15])
        p.drawRightString(col_preco + 20, y, f"{item.preco:,.2f}")
        p.drawRightString(col_subtotal + 20, y, f"{subtotal:,.2f}")
        y -= linha_altura

    # Totais da última página
    p.line(margem_esq, y + 4, largura - 40, y + 4)
    p.setFont("Helvetica-Bold", 9)
    y -= 10
    p.drawRightString(col_quant + 50, y, f"Qtd pág.: {total_qtd_pagina:,.0f}")
    p.drawRightString(col_subtotal + 20, y, f"Subtotal pág.: R$ {total_pagina:,.2f}")
    y -= 20
    p.drawRightString(col_quant + 50, y, f"Qtd total: {total_qtd_geral:,.0f}")
    p.drawRightString(col_subtotal + 20, y, f"Total geral: R$ {total_geral:,.2f}")

    # Número da página
    p.setFont("Helvetica", 8)
    p.drawRightString(largura - 40, 30, f"Página {p.getPageNumber()}")

    p.showPage()
    p.save()
    return response



# 01/07/2026 relatorio em PDF html
@login_required(login_url='logar')
def exportar_defeito_pdf(request, pk):
    template_name = 'defeito_pdf.html'
    pedido = get_object_or_404(Defeito, pk=pk)
    itens = pedido.itens.all()
    
    # Criamos uma lista nova calculando o subtotal direto no Python
    itens_processados = []
    total_geral = 0
    
    for item in itens:
        subtotal = item.quantidade * item.preco
        total_geral += subtotal
        
        # Anexamos o valor calculado dentro do próprio objeto item
        item.subtotal_calculado = f"{subtotal:.2f}".replace('.', ',')
        item.preco_formatado = f"{item.preco:.2f}".replace('.', ',')
        itens_processados.append(item)
    
    contexto = {
        'pedido': pedido,
        'itens': itens_processados,
        'total_geral': f"{total_geral:.2f}".replace('.', ','),
    }
    
    html_string = render_to_string(template_name, contexto)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Defeito_No_{pedido.pk:05d}.pdf"'
    
    pisa_status = pisa.CreatePDF(html_string, dest=response)
    if pisa_status.err:
        return HttpResponse('Erro ao gerar o arquivo PDF', status=500)
        
    return response


# 03/09/2026 - Editar novo com bloqueio se status diferente de NA
@login_required(login_url='logar')
@transaction.atomic
def editar_pedido(request, pk):

    pedido = get_object_or_404(
        Defeito.objects.select_related(
            "empresa",
            "usuario"
        ),
        pk=pk
    )

    # ==========================================================
    # PRODUTOS PERMITIDOS PARA O USUÁRIO
    # ==========================================================

    if (
        request.user.is_superuser
        or request.user.username.lower() == "administrador"
    ):

        produtos_permitidos = Produtos.objects.all()

    else:

        profile = getattr(
            request.user,
            "profile",
            None
        )

        if profile:

            empresas_permitidas = profile.empresas.all()

            produtos_permitidos = Produtos.objects.filter(
                empresa__in=empresas_permitidas
            )

        else:

            produtos_permitidos = Produtos.objects.none()

    # ==========================================================
    # POST
    # ==========================================================

    if request.method == "POST":

        post_data = request.POST.copy()

        # ======================================================
        # CORRIGE PREÇOS COM VÍRGULA
        # ======================================================

        for key, value in list(post_data.items()):

            if key.startswith("itens-") and key.endswith("-preco"):

                if isinstance(value, str):

                    post_data[key] = value.replace(",", ".")

        # ======================================================
        # FORM PRINCIPAL
        # ======================================================

        form = PedidoForm(
            post_data,
            instance=pedido
        )

        # ======================================================
        # FORMSET
        # ======================================================

        formset = PedidoItemFormSet(
            post_data,
            instance=pedido
        )

        # ======================================================
        # CONFIGURA PRODUTOS DE CADA FORM
        # ======================================================

        for item_form in formset.forms:

            # --------------------------------------------------
            # PRODUTO ENVIADO NO POST
            # --------------------------------------------------

            produto_id = item_form.data.get(
                item_form.add_prefix("produto")
            )

            if produto_id:

                item_form.fields["produto"].queryset = (
                    produtos_permitidos
                    .filter(pk=produto_id)
                    .select_related("empresa")
                )

            else:

                produto_atual_id = getattr(
                    item_form.instance,
                    "produto_id",
                    None
                )

                if produto_atual_id:

                    item_form.fields["produto"].queryset = (
                        produtos_permitidos
                        .filter(pk=produto_atual_id)
                        .select_related("empresa")
                    )

                else:

                    item_form.fields["produto"].queryset = (
                        Produtos.objects.none()
                    )

        # ======================================================
        # VALIDAÇÕES
        # ======================================================

        form_valido = form.is_valid()
        formset_valido = formset.is_valid()

        # ======================================================
        # PROTEÇÃO DE STATUS
        #
        # SOMENTE ITENS COM STATUS "NA" PODEM SER
        # ALTERADOS OU EXCLUÍDOS.
        # ======================================================

        erro_status = False

        if formset_valido:

            for item_form in formset.forms:

                # ----------------------------------------------
                # ITEM NOVO
                #
                # Item sem pk ainda não existe no banco.
                # Portanto pode ser incluído normalmente.
                # ----------------------------------------------

                if not item_form.instance.pk:
                    continue

                item = item_form.instance

                # ----------------------------------------------
                # STATUS DO ITEM
                # ----------------------------------------------

                status_item = (
                    str(item.status).strip().upper()
                    if item.status is not None
                    else ""
                )

                # ----------------------------------------------
                # ITENS DIFERENTES DE NA
                # NÃO PODEM SER ALTERADOS OU EXCLUÍDOS
                # ----------------------------------------------

                if status_item != "NA":

                    foi_excluido = item_form.cleaned_data.get(
                        "DELETE",
                        False
                    )

                    foi_alterado = item_form.has_changed()

                    if foi_excluido or foi_alterado:

                        erro_status = True

                        item_form.add_error(
                            None,
                            (
                                f"O item "
                                f"'{item.produto}' "
                                f"não pode ser alterado ou excluído "
                                f"porque está com status "
                                f"'{item.status}'."
                            )
                        )

        # ======================================================
        # DEBUG
        # ======================================================

        print("======================================")
        print("DEBUG EDITAR PEDIDO")
        print("======================================")

        print("Pedido ID:", pedido.pk)

        print("Form válido?", form_valido)
        print("Formset válido?", formset_valido)

        print("Erro de status?", erro_status)

        print("Erros form:")
        print(form.errors)

        print("Erros formset:")
        print(formset.errors)

        print("Erros non form:")
        print(formset.non_form_errors())

        # ======================================================
        # SALVAR
        # ======================================================

        if (
            form_valido
            and formset_valido
            and not erro_status
        ):

            pedido = form.save(
                commit=False
            )

            pedido.usuario = request.user

            pedido.save()

            formset.instance = pedido

            formset.save()

            messages.success(
                request,
                "Pedido alterado com sucesso!"
            )

            return redirect(
                "dlancar:pedido_detalhe",
                pk=pedido.pk
            )

        # ======================================================
        # MENSAGEM DE ERRO
        # ======================================================

        if erro_status:

            messages.error(
                request,
                (
                    "Um ou mais itens não podem ser "
                    "alterados ou excluídos porque "
                    "possuem status diferente de NA."
                )
            )

        else:

            messages.error(
                request,
                "Corrija os erros antes de salvar as alterações."
            )

    # ==========================================================
    # GET
    # ==========================================================

    else:

        form = PedidoForm(
            instance=pedido
        )

        formset = PedidoItemFormSet(
            instance=pedido
        )

        # ======================================================
        # CONFIGURA OS PRODUTOS DOS ITENS EXISTENTES
        # ======================================================

        for item_form in formset.forms:

            produto_id = getattr(
                item_form.instance,
                "produto_id",
                None
            )

            if produto_id:

                item_form.fields["produto"].queryset = (
                    produtos_permitidos
                    .filter(pk=produto_id)
                    .select_related("empresa")
                )

            else:

                # ----------------------------------------------
                # LINHA NOVA / VAZIA
                # ----------------------------------------------

                item_form.fields["produto"].queryset = (
                    Produtos.objects.none()
                )

    # ==========================================================
    # RENDER
    # ==========================================================

    return render(
        request,
        "editar_pedido.html",
        {
            "form": form,
            "formset": formset,
            "pedido": pedido,
            "motivos": MotivoDefeito.objects.all(),
        },
    )



# 26/08/2026 novo teste levar produtos para editar e aceitar inserir novo
@login_required(login_url='logar')
@transaction.atomic
def editar_pedido__(request, pk):

    pedido = get_object_or_404(
        Defeito.objects.select_related(
            "empresa",
            "usuario"
        ),
        pk=pk
    )

    # ==========================================================
    # PRODUTOS PERMITIDOS PARA O USUÁRIO
    # ==========================================================

    if (
        request.user.is_superuser
        or request.user.username.lower() == "administrador"
    ):

        produtos_permitidos = Produtos.objects.all()

    else:

        profile = getattr(
            request.user,
            "profile",
            None
        )

        if profile:

            empresas_permitidas = profile.empresas.all()

            produtos_permitidos = Produtos.objects.filter(
                empresa__in=empresas_permitidas
            )

        else:

            produtos_permitidos = Produtos.objects.none()

    # ==========================================================
    # POST
    # ==========================================================

    if request.method == "POST":

        post_data = request.POST.copy()

        # ------------------------------------------------------
        # Corrige preços com vírgula
        # ------------------------------------------------------

        for key, value in list(post_data.items()):

            if (
                key.startswith("itens-")
                and key.endswith("-preco")
                and isinstance(value, str)
            ):

                post_data[key] = value.replace(",", ".")

        # ------------------------------------------------------
        # Form principal
        # ------------------------------------------------------

        form = PedidoForm(
            post_data,
            instance=pedido
        )

        # ------------------------------------------------------
        # Formset
        # ------------------------------------------------------

        formset = PedidoItemFormSet(
            post_data,
            instance=pedido
        )

        # ------------------------------------------------------
        # Configura queryset de produto de cada formulário
        # ------------------------------------------------------

        for item_form in formset.forms:

            campo_produto = item_form.add_prefix("produto")

            produto_id = item_form.data.get(
                campo_produto
            )

            # Produto enviado pelo navegador
            if produto_id:

                item_form.fields["produto"].queryset = (
                    produtos_permitidos
                    .filter(
                        pk=produto_id
                    )
                    .select_related(
                        "empresa"
                    )
                )

            # Produto já existente no banco
            elif getattr(
                item_form.instance,
                "produto_id",
                None
            ):

                item_form.fields["produto"].queryset = (
                    produtos_permitidos
                    .filter(
                        pk=item_form.instance.produto_id
                    )
                    .select_related(
                        "empresa"
                    )
                )

            # Linha nova vazia
            else:

                item_form.fields["produto"].queryset = (
                    Produtos.objects.none()
                )

        # ------------------------------------------------------
        # Validação
        # ------------------------------------------------------

        if form.is_valid() and formset.is_valid():

            pedido = form.save(
                commit=False
            )

            # Mantém o usuário que fez a alteração
            pedido.usuario = request.user

            pedido.save()

            # --------------------------------------------------
            # Salva os itens
            # --------------------------------------------------

            formset.instance = pedido
            formset.save()

            messages.success(
                request,
                "Pedido alterado com sucesso!"
            )

            return redirect(
                "dlancar:pedido_detalhe",
                pk=pedido.pk
            )

        else:

            print("======================================")
            print("DEBUG EDITAR PEDIDO")
            print("======================================")
            print("Pedido:", pedido.pk)
            print("Form válido:", form.is_valid())
            print("Form errors:", form.errors)
            print("Formset válido:", formset.is_valid())
            print("Formset errors:", formset.errors)
            print(
                "Non form errors:",
                formset.non_form_errors()
            )
            print("======================================")

            messages.error(
                request,
                "Corrija os erros antes de salvar as alterações."
            )

    # ==========================================================
    # GET
    # ==========================================================

    else:

        form = PedidoForm(
            instance=pedido
        )

        formset = PedidoItemFormSet(
            instance=pedido
        )

        # ------------------------------------------------------
        # Para cada item existente, disponibiliza somente
        # o produto daquele item.
        #
        # A linha extra permanece vazia.
        # ------------------------------------------------------

        for item_form in formset.forms:

            produto_id = getattr(
                item_form.instance,
                "produto_id",
                None
            )

            if produto_id:

                item_form.fields["produto"].queryset = (
                    produtos_permitidos
                    .filter(
                        pk=produto_id
                    )
                    .select_related(
                        "empresa"
                    )
                )

            else:

                item_form.fields["produto"].queryset = (
                    Produtos.objects.none()
                )

    # ==========================================================
    # MOTIVOS
    # ==========================================================

    motivos = MotivoDefeito.objects.all()

    # ==========================================================
    # RENDER
    # ==========================================================

    return render(
        request,
        "editar_pedido.html",
        {
            "form": form,
            "formset": formset,
            "pedido": pedido,
            "motivos": motivos,
        }
    )

      
    
    
# 02/09/2026 - Localizar um pedido - teste
@login_required(login_url='logar')
def localizar_pedido(request):

    numero = request.GET.get("numero", "").strip()

    pedido = None
    mensagem = None

    if numero:

        queryset = (
            Defeito.objects
            .select_related("empresa", "usuario")
            .prefetch_related(
                "itens__produto",
                "itens__motivo",
            )
        )

        # ==========================================================
        # SEGURANÇA
        # Usuário normal somente nas empresas permitidas
        # ==========================================================

        if not (
            request.user.is_superuser
            or request.user.username.lower() == "administrador"
        ):

            profile = getattr(
                request.user,
                "profile",
                None
            )

            if profile:

                empresas_permitidas = profile.empresas.all()

                queryset = queryset.filter(
                    empresa__in=empresas_permitidas
                )

            else:

                queryset = queryset.none()

        # ==========================================================
        # LOCALIZA O PEDIDO
        # ==========================================================

        pedido = queryset.filter(
            numero__iexact=numero
        ).first()

        if not pedido:

            mensagem = (
                f"O pedido/defeito '{numero}' "
                f"não foi encontrado."
            )

    return render(
        request,
        "localizar_pedido.html",
        {
            "numero": numero,
            "pedido": pedido,
            "mensagem": mensagem,
        },
    )
    
    

##########################################################

'''
# Novo editar pedidos para testar lentidão 25/08/2026 - 17:48
@login_required_bkp(login_url='logar')
@transaction.atomic
def editar_pedido(request, pk):

    pedido = get_object_or_404(Defeito, pk=pk)

    # ==========================================================
    # PRODUTOS PERMITIDOS PARA O USUÁRIO
    # ==========================================================

    if (
        request.user.is_superuser
        or request.user.username.lower() == "administrador"
    ):

        produtos_permitidos = Produtos.objects.all()

    else:

        profile = getattr(
            request.user,
            "profile",
            None
        )

        if profile:

            empresas_permitidas = profile.empresas.all()

            produtos_permitidos = Produtos.objects.filter(
                empresa__in=empresas_permitidas
            )

        else:

            produtos_permitidos = Produtos.objects.none()


    # ==========================================================
    # POST
    # ==========================================================

    if request.method == "POST":

        # ------------------------------------------------------
        # Faz cópia do POST para tratar os preços
        # ------------------------------------------------------

        post_data = request.POST.copy()


        # ------------------------------------------------------
        # Corrige vírgula decimal
        # ------------------------------------------------------

        for key, value in list(post_data.items()):

            if (
                key.startswith("itens-")
                and key.endswith("-preco")
            ):

                if isinstance(value, str):

                    post_data[key] = value.replace(",", ".")


        # ------------------------------------------------------
        # Form principal
        # ------------------------------------------------------

        form = PedidoForm(
            post_data,
            instance=pedido
        )


        # ------------------------------------------------------
        # Formset
        # ------------------------------------------------------

        formset = PedidoItemFormSet(
            post_data,
            instance=pedido
        )


        # ======================================================
        # PRODUTOS DO POST
        #
        # Pegamos somente os IDs que realmente foram enviados.
        #
        # NÃO carregamos 50.000 produtos.
        # ======================================================

        produtos_post = []

        for key, value in post_data.items():

            if (
                key.startswith("itens-")
                and key.endswith("-produto")
            ):

                if value:

                    try:

                        produtos_post.append(
                            int(value)
                        )

                    except (ValueError, TypeError):

                        pass


        produtos_post = list(
            set(produtos_post)
        )


        # ======================================================
        # CONFIGURA OS CAMPOS PRODUTO DO FORMSET
        #
        # Somente os produtos efetivamente enviados ficam
        # disponíveis para validação.
        # ======================================================

        queryset_produtos_post = (
            produtos_permitidos.filter(
                pk__in=produtos_post
            )
        )


        for f in formset.forms:

            f.fields["produto"].queryset = (
                queryset_produtos_post
            )


        # ======================================================
        # DEBUG
        # ======================================================

        print("==== DEBUG EDITAR PEDIDO ====")
        print("Pedido ID:", pedido.pk)
        print("Produtos enviados:", produtos_post)
        print("Form válido?", form.is_valid())
        print("Formset válido?", formset.is_valid())
        print("Erros form:", form.errors)
        print("Erros formset:", formset.errors)
        print(
            "Erros non form:",
            formset.non_form_errors()
        )


        # ======================================================
        # SALVA
        # ======================================================

        if form.is_valid() and formset.is_valid():

            pedido = form.save(
                commit=False
            )


            # Mantém usuário da alteração

            pedido.usuario = request.user

            pedido.save()


            # Garante vínculo correto

            formset.instance = pedido

            formset.save()


            messages.success(
                request,
                "Pedido alterado com sucesso!"
            )


            return redirect(
                "dlancar:pedido_detalhe",
                pk=pedido.pk
            )


        messages.error(
            request,
            "Corrija os erros antes de salvar as alterações."
        )


    # ==========================================================
    # GET
    # ==========================================================

    else:

        form = PedidoForm(
            instance=pedido
        )


        formset = PedidoItemFormSet(
            instance=pedido
        )


        # ======================================================
        # MUITO IMPORTANTE
        #
        # No GET não carregamos todos os produtos.
        #
        # Para cada item existente, carregamos SOMENTE o
        # produto que já está naquele item.
        # ======================================================

        for f in formset.forms:

            produto_atual = (
                f.instance.produto
                if f.instance.pk
                else None
            )

            if produto_atual:

                # Carrega somente o produto que já está
                # vinculado ao item do pedido.
                f.fields["produto"].queryset = (
                    Produtos.objects.filter(
                        pk=produto_atual.pk
                    )
                )

            else:

                # Linha extra: não carrega os 50.000 produtos.
                f.fields["produto"].queryset = (
                    Produtos.objects.none()
                )


    # ==========================================================
    # MOTIVOS
    # ==========================================================

    motivos = MotivoDefeito.objects.all()


    # ==========================================================
    # RENDER
    #
    # NÃO enviamos mais:
    #
    # "produtos": produtos
    #
    # ==========================================================

    return render(
        request,
        "editar_pedido.html",
        {
            "form": form,
            "formset": formset,
            "pedido": pedido,
            "motivos": motivos,
        },
    )
'''


'''
# Nova view editar pedito 08/07/2026
@login_required(login_url='logar')
@transaction.atomic
def editar_pedido(request, pk):
    pedido = get_object_or_404(Defeito, pk=pk)

    if request.method == "POST":
        # Faz uma cópia do POST para tratar os preços
        post_data = request.POST.copy()

        # Corrige vírgula decimal antes da validação do formset
        for key, value in list(post_data.items()):
            if key.startswith("itens-") and key.endswith("-preco"):
                if isinstance(value, str):
                    post_data[key] = value.replace(",", ".")

        # Form principal ligado ao pedido existente
        form = PedidoForm(
            post_data,
            instance=pedido
        )

        # Formset ligado ao pedido existente
        formset = PedidoItemFormSet(
            post_data,
            instance=pedido
        )

        print("==== DEBUG EDITAR PEDIDO ====")
        print("Pedido ID:", pedido.pk)
        print("POST:", post_data)
        print("Form válido?", form.is_valid())
        print("Formset válido?", formset.is_valid())
        print("Erros form:", form.errors)
        print("Erros formset:", formset.errors)
        print("Erros non form:", formset.non_form_errors())

        if form.is_valid() and formset.is_valid():
            pedido = form.save(commit=False)

            # Mantém usuário atual da alteração
            pedido.usuario = request.user
            pedido.save()

            # Garante vínculo correto com o pedido existente
            formset.instance = pedido
            formset.save()

            messages.success(
                request,
                "Pedido alterado com sucesso!"
            )

            return redirect(
                "dlancar:pedido_detalhe",
                pk=pedido.pk
            )

        messages.error(
            request,
            "Corrija os erros antes de salvar as alterações."
        )

    else:
        # GET: carrega dados existentes
        form = PedidoForm(
            instance=pedido
        )

        formset = PedidoItemFormSet(
            instance=pedido
        )

    # ==========================================================
    # PRODUTOS DISPONÍVEIS PARA O USUÁRIO
    # ==========================================================

    if (
        request.user.is_superuser
        or request.user.username.lower() == "administrador"
    ):
        produtos = Produtos.objects.all().order_by("descricao")

    else:
        empresas_permitidas = request.user.profile.empresas.all()

        produtos = Produtos.objects.filter(
            empresa__in=empresas_permitidas
        ).order_by("descricao")

    return render(
        request,
        "editar_pedido.html",
        {
            "form": form,
            "formset": formset,
            "pedido": pedido,

            "produtos": produtos,

            "motivos": MotivoDefeito.objects.all(),
        },
    )
'''
    
# 24/08/2026
@login_required(login_url='logar')
def buscar_produtos_ajax(request):
    termo = request.GET.get("q", "").strip()
    empresa_id = request.GET.get("empresa_id", "").strip()

    # ==========================================================
    # EMPRESA OBRIGATÓRIA
    # ==========================================================

    if not empresa_id:
        return JsonResponse({
            "results": [],
            "error": "Favor escolher a empresa primeiro."
        })

    # ==========================================================
    # MÍNIMO DE 2 CARACTERES
    # ==========================================================

    if len(termo) < 2:
        return JsonResponse({
            "results": []
        })

    # ==========================================================
    # PRODUTOS DA EMPRESA SELECIONADA
    # ==========================================================

    produtos = Produtos.objects.filter(
        empresa_id=empresa_id
    )

    # ==========================================================
    # SEGURANÇA DO USUÁRIO
    # ==========================================================

    if not (
        request.user.is_superuser
        or request.user.username.lower() == "administrador"
    ):

        profile = getattr(
            request.user,
            "profile",
            None
        )

        if not profile:
            return JsonResponse({
                "results": [],
                "error": "Usuário sem empresas permitidas."
            })

        empresas_permitidas = profile.empresas.all()

        produtos = produtos.filter(
            empresa__in=empresas_permitidas
        )

    # ==========================================================
    # BUSCA
    # ==========================================================

    produtos = produtos.filter(
        Q(codprod__icontains=termo) |
        Q(descricao__icontains=termo) |
        Q(referencia__icontains=termo)
    )

    # ==========================================================
    # RETORNA SOMENTE O NECESSÁRIO
    # ==========================================================

    produtos = produtos.only(
        "id",
        "codprod",
        "descricao",
        "precoc"
    ).order_by("codprod")[:30]

    # ==========================================================
    # RESULTADOS
    # ==========================================================

    resultados = []

    for produto in produtos:

        resultados.append({
            "id": produto.id,
            "text": f"{produto.codprod} - {produto.descricao}",
            "preco": float(produto.precoc or 0),
        })

    return JsonResponse({
        "results": resultados
    })
    
    
            
            
#################### 11/07/2026 #################
@login_required()
def lista_defeitos(request):
    defeitos_list = Defeito.objects.all().order_by('-id')
    
    # Captura os parâmetros usando as chaves curtas e seguras 'di' e 'df'
    termo_busca = request.GET.get('q', '')
    data_inicial = request.GET.get('di', '')  # MUDADO AQUI: agora lê 'di'
    data_final = request.GET.get('df', '')    # MUDADO AQUI: agora lê 'df'
    
    if termo_busca:
        defeitos_list = defeitos_list.filter(
            id__icontains=termo_busca) | defeitos_list.filter(
            numero__icontains=termo_busca
        ) | defeitos_list.filter(
            empresa__razaosocial__icontains=termo_busca
        )
        
    if data_inicial:
        try:
            dt_ini = datetime.strptime(data_inicial, '%Y-%m-%d')
            defeitos_list = defeitos_list.filter(data_lancamento__gte=dt_ini)
        except ValueError:
            pass
            
    if data_final:
        try:
            dt_fim = datetime.strptime(data_final, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
            defeitos_list = defeitos_list.filter(data_lancamento__lte=dt_fim)
        except ValueError:
            pass
        
    paginator = Paginator(defeitos_list, 10)
    page_number = request.GET.get('page')
    defeitos = paginator.get_page(page_number)
        
    return render(
        request, 
        "lista_defeitos.html", 
        {
            "defeitos": defeitos,
            "termo_busca": termo_busca,
            "data_inicial": data_inicial,
            "data_final": data_final
        }
    )


# Teste 15/07/2026 usuário adm
@login_required()
def dashboard_defeitos(request):
    data_inicial = request.GET.get('di', '')
    data_final = request.GET.get('df', '')
    usuario_filtrado = request.GET.get('usuario_filtro', '')

    # 1. INICIALIZAÇÃO DA BUSCA
    itens = PedidoItem.objects.none()
    usuarios_lista = User.objects.none()

    # 2. SE FOR SUPERUSUÁRIO, CARREGA OS FUNCIONÁRIOS PARA O SELECT
    if request.user.is_superuser:
        usuarios_lista = User.objects.filter(is_active=True).order_by('username')

    # REGRA: Só processa se houver período de datas preenchido
    if data_inicial and data_final:
        
        # 3. CONTROLE DE ACESSO BASEADO NA ESTRUTURA REAL (DAUTH / DLOJA)
        if request.user.is_superuser:
            itens = PedidoItem.objects.all()
        else:
            # Captura o profile do aplicativo dauth do usuário logado (shoes, antonio, etc.)
            usuario_profile = getattr(request.user, 'profile', None)
            
            # CONFIRMADO PELO PRINT: O relacionamento Many-to-Many se chama 'empresas'
            if usuario_profile and hasattr(usuario_profile, 'empresas') and usuario_profile.empresas.exists():
                # Filtra estritamente os defeitos cujas empresas estejam na lista do usuário logado
                itens = PedidoItem.objects.filter(pedido__empresa__in=usuario_profile.empresas.all())
            else:
                # Se o usuário não tiver nenhuma empresa selecionada na caixinha, bloqueia
                itens = PedidoItem.objects.none()

        # 4. FILTRO GERENCIAL DE USUÁRIO (PARA O ADMIN)
        if usuario_filtrado and usuario_filtrado != "todos":
            itens = itens.filter(pedido__usuario_id=usuario_filtrado)

        # 5. FILTRAGEM POR DATA ATÉ O ÚLTIMO SEGUNDO DO DIA
        try:
            dt_ini = datetime.strptime(data_inicial, '%Y-%m-%d')
            dt_fim = datetime.strptime(data_final, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
            itens = itens.filter(pedido__data_lancamento__gte=dt_ini, pedido__data_lancamento__lte=dt_fim)
        except ValueError:
            itens = PedidoItem.objects.none()

    # CÁLCULO DO GRÁFICO DE MOTIVOS (PIZZA)
    dados_motivos = itens.values('motivo__motivo').annotate(total=Sum('quantidade')).order_by('-total')
    motivos_labels, motivos_valores = [], []
    for item in dados_motivos:
        if item['total']:
            motivos_labels.append(str(item.get('motivo__motivo') or 'Não Informado'))
            motivos_valores.append(int(item['total']))

    # CÁLCULO DO GRÁFICO DE PRODUTOS (BARRAS HORIZONTAIS)
    dados_produtos = itens.values('produto__codprod', 'produto__descricao').annotate(total=Sum('quantidade')).order_by('-total')[:10]
    if not dados_produtos.exists() and itens.exists():
        dados_produtos = itens.values('produto__codprod', 'produto__descricao').annotate(total=Sum('quantidade')).order_by('-total')[:10]

    # Novo em 15/07/2026 concatenar
    produtos_labels, produtos_valores = [], []
    for item in dados_produtos:
        if item['total']:
            # Recupera o código e a descrição do dicionário
            codprod = item.get('produto__codprod', '')
            descricao = item.get('produto__descricao') or f"Produto ID {item.get('produto__id')}"
            
            # Junta o código e a descrição no mesmo texto
            txt = f"[{codprod}] - {descricao}" if codprod else descricao
            
            produtos_labels.append(str(txt))
            produtos_valores.append(int(item['total']))
    

    #for item in dados_produtos:
    #    if item['total']:
    #        txt = item.get('produto__descricao') or item.get('produto__descricao') or f"Produto ID {item.get('produto__id')}"
    #        produtos_labels.append(str(txt))
    #        produtos_valores.append(int(item['total']))

    graf_motivos = {"labels": motivos_labels, "data": motivos_valores} if motivos_valores else None
    graf_produtos = {"labels": produtos_labels, "data": produtos_valores} if produtos_valores else None

    return render(
        request,
        "dashboard_defeitos.html",
        {
            "graf_motivos": json.dumps(graf_motivos) if graf_motivos else "null",
            "graf_produtos": json.dumps(graf_produtos) if graf_produtos else "null",
            "data_inicial": data_inicial,
            "data_final": data_final,
            "usuarios_lista": usuarios_lista,
            "usuario_filtrado": usuario_filtrado,
        }
    )


#--------------------------------------


@login_required(login_url='logar')
def registrar_envio_fabrica(request):
    template_name = 'registrar_envio.html'
    if request.method == "POST":
        numero_nota = request.POST.get("numero_nota")
        data_envio = request.POST.get("data_envio")
        itens_selecionados = request.POST.getlist("itens_defeito")

        if not numero_nota or not data_envio:
            messages.error(request, "Por favor, preencha o número da nota e a data de envio.")
            return redirect("dlancar:registrar_envio_fabrica") # CORRIGIDO: Adicionado o prefixo 'dlancar:'

        if not itens_selecionados:
            messages.error(request, "Selecione ao menos um produto com status 'Na Loja' para enviar.")
            return redirect("dlancar:registrar_envio_fabrica") # CORRIGIDO: Adicionado o prefixo 'dlancar:'

        # Cria o registro do Envio
        envio = EnvioFabrica.objects.create(
            numero_nota=numero_nota,
            data_envio=data_envio
        )

        # Atualiza apenas os itens da loja que pertencem ao usuário logado (segurança extra)
        itens_atualizar = PedidoItem.objects.filter(
            id__in=itens_selecionados, 
            status="NA",
            pedido__usuario=request.user # Garante que só altera itens do próprio usuário
        )
        
        quantidade_atualizada = 0
        for item in itens_atualizar:
            item.status = "EV"
            item.envio_fabrica = envio
            item.save()
            quantidade_atualizada += 1

        messages.success(request, f"Sucesso! {quantidade_atualizada} iten(s) vinculado(s) à Nota Fiscal {numero_nota} e alterado(s) para 'Enviado'.")
        return redirect("dlancar:registrar_envio_fabrica") # CORRIGIDO: Adicionado o prefixo 'dlancar:'

    # GET: Filtra apenas itens do usuário logado que estejam com status "Na Loja"
    itens_na_loja = PedidoItem.objects.filter(
        status="NA",
        pedido__usuario=request.user # FILTRO ATIVADO: Apenas produtos do usuário logado
    ).select_related('pedido', 'produto', 'motivo')
    
    context = {
        "itens_na_loja": itens_na_loja,
        "data_hoje": timezone.now().strftime("%Y-%m-%d")
    }
    return render(request, template_name, context)

