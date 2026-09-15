from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count, Sum, Avg, Q
from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required

from dloja.models import Loja
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dlancar.models import Defeito, PedidoItem
from dproduto.models import Produtos
from django.utils.dateparse import parse_date
import json
from datetime import datetime, time
#from dauth.models import User, Profile


@login_required(login_url='/auth/logar')
def dashboard2(request):
    # 1. Busca todas as empresas que este usuário tem permissão para acessar
    minhas_empresas = request.user.profile.empresas.all()
    
    # 2. Pega a empresa atual da sessão. Se não houver, pega a primeira da lista
    empresa_atual_id = request.session.get('empresa_ativa_id')
    
    empresa_ativa = None
    produtos = []
    
    if minhas_empresas.exists():
        if empresa_atual_id:
            empresa_ativa = minhas_empresas.filter(id=empresa_atual_id).first()
        
        # Fallback caso a sessão esteja vazia ou com ID inválido
        if not empresa_ativa:
            empresa_ativa = minhas_empresas.first()
            request.session['empresa_ativa_id'] = empresa_ativa.id
            
        # 3. Busca apenas os produtos que pertencem à empresa ativa selecionada
        produtos = Produtos.objects.filter(empresa=empresa_ativa)

    context = {
        'minhas_empresas': minhas_empresas,
        'empresa_ativa': empresa_ativa,
        'produtos': produtos,
    }
    return render(request, 'dashboard2.html', context)


@login_required(login_url='/auth/logar')
def alternar_empresa(request, empresa_id):
    # Garante que o usuário só mude para uma empresa à qual ele realmente pertença
    empresa = get_object_or_404(request.user.profile.empresas, id=empresa_id)
    request.session['empresa_ativa_id'] = empresa.id
    return redirect('dashboard')



@login_required(login_url='/auth/logar')
def dashboard(request):
    # Novo em 17/07/2026
    user = request.user

    if user.is_superuser:
        empresas = Loja.objects.all().order_by("razaosocial")
    else:
        profile = user.profile
        empresas = profile.empresas.all().order_by("razaosocial")
    # Fim 17/07/2026
    
    
    itens = PedidoItem.objects.select_related(
        "produto",
        "produto__marca",
        "produto__fabrica",
        "produto__empresa",
        "pedido",
        "pedido__empresa",
        )
    
    # 17/07/2026 se não é supervisor, lista apenas o usuário logado.
    if not request.user.is_superuser:
        itens = itens.filter(
            pedido__empresa__in=request.user.profile.empresas.all()
        )
    
    
    # Mais recente para filtros, teste
    empresa_id = request.GET.get("empresa")
    fabrica_id = request.GET.get("fabrica")
    marca_id = request.GET.get("marca")

    if empresa_id:
        itens = itens.filter(pedido__empresa_id=empresa_id)

    if fabrica_id:
        itens = itens.filter(produto__fabrica_id=fabrica_id)

    if marca_id:
        itens = itens.filter(produto__marca_id=marca_id)

    # Filtro de datas
    data_ini = request.GET.get("data_ini")
    data_fim = request.GET.get("data_fim")
    
    if data_ini:
        data_ini = datetime.strptime(data_ini, "%Y-%m-%d")
        itens = itens.filter(pedido__data_lancamento__gte=data_ini)

    if data_fim:
        data_fim = datetime.strptime(data_fim, "%Y-%m-%d")
        data_fim = datetime.combine(data_fim, time.max)  # 23:59:59
        itens = itens.filter(pedido__data_lancamento__lte=data_fim)
 
    
   
    # =========================
    # CARDS (somatórios)
    # =========================
    #total_itens = itens.aggregate(sum=Sum("quantidade"))["sum"] or 0

    total_itens = itens.filter(status__in=["NA"]).aggregate(sum=Sum("quantidade"))["sum"] or 0
         
       
    total_empresas = (
        itens.values("empresa")
        .filter(status__in=["NA"])
        .distinct()
        .count()
    )
    
    # Isso traz apenas registros com status "NA" ou "BX"
    #Model.objects.filter(status__in=["NA", "BX"])
    
    
    total_fabricas = (
        itens.values("produto__fabrica")
        .distinct()
        .count()
    )

    total_marcas = (
        itens.values("produto__marca")
        .distinct()
        .count()
    )


    # Grafico top 3 itens
    ranking = ( 
        itens
        .values("produto__codprod", "produto__descricao")
        .filter(status__in=["NA"])
        .annotate(total_ranking=Sum('quantidade')) 
        .order_by('-total_ranking')[:3] # Top3
    )

    graf_ranking = {
        "labels": [i["produto__descricao"] for i in ranking],
        "data": [i["total_ranking"] for i in ranking],
    }


   ## Ranking produtos
    ranking_produtos = (
        itens
        .values(
            'produto__id',
            'produto__descricao',
            'produto__unidade'
        )
        .filter(status__in=["NA"])
        .annotate(
            total_quantidade=Sum('quantidade')
        )
        .order_by('-total_quantidade')[:3]
    )


    ranking_produtos_empresa = (
        itens
        .values(
            'produto__empresa__razaosocial'
        )
        .filter(status__in=["NA"])
        .annotate(
            total_quantidade_emp=Sum('quantidade')
        )
        .order_by('-total_quantidade_emp')[:3]
    )
    
   
  

    # =========================
    # GRÁFICOS (já funcionando)
    # =========================
    graf_empresa_qs = (
        itens
        .values("pedido__empresa__razaosocial")
        .filter(status__in=["NA"])
        #.exclude(status="NA")
        .annotate(total=Sum("quantidade"))
        .order_by("-total")[:5]
    )

    graf_empresa = {
        "labels": [i["pedido__empresa__razaosocial"] for i in graf_empresa_qs],
        "data": [i["total"] for i in graf_empresa_qs],
    }


    ################################################################################
    # Gráfico Média items por empresa 
    media_estoque_empresa = (
        itens
        .values("pedido__empresa__razaosocial")
        .filter(status__in=["NA"])
        #.exclude(status="NA")
        .annotate(media_estoque_emp=Avg("quantidade"))
        .order_by("-media_estoque_emp")[:5]
    )

    graf_media_empresa = {
        "labels": [i["pedido__empresa__razaosocial"] for i in media_estoque_empresa],
        "data": [i["media_estoque_emp"] for i in media_estoque_empresa],
    }
    
    # Fim Gráfico média itens por empresa
    ################################################################################


    ###############################################################################
    # Gráfico Itens Fabrica
    itens_por_fabrica = (
        itens
        .values("produto__fabrica__razaosocial")
        .filter(status__in=["NA"])
        #.exclude(status="NA")
        .annotate(total_itens_fab=Sum("quantidade"))
        .order_by("-total_itens_fab")[:5]
    )

    graf_fabrica = {
        "labels": [i["produto__fabrica__razaosocial"] for i in itens_por_fabrica],
        "data": [i["total_itens_fab"] for i in itens_por_fabrica],
    }

   # Grafico média fabrica
    media_itens_por_fabrica = (
        itens
        .values("produto__fabrica__razaosocial")
        .filter(status__in=["NA"])
        #.exclude(status="NA")
        .annotate(total_itens=Avg("quantidade"))
        .order_by("-total_itens")[:5]
    )

    graf_media_fabrica = {
        "labels": [i["produto__fabrica__razaosocial"] for i in media_itens_por_fabrica],
        "data": [i["total_itens"] for i in media_itens_por_fabrica],
    }


 # Marcas ##################################################################################
    itens_por_marca = (
    itens
    .values("produto__marca__nome_marca")
    .filter(status__in=["NA"])
    #.exclude(status="NA")
    .annotate(total_itens=Sum("quantidade"))
    .order_by("-total_itens")[:5]
)

    graf_marca = {
        "labels": [i["produto__marca__nome_marca"] for i in itens_por_marca],
        "data": [i["total_itens"] for i in itens_por_marca],
    }

    # Média itens por marca
    media_itens_por_marca = (
        itens
        .values("produto__marca__nome_marca")
        .filter(status__in=["NA"])
        #.exclude(status="NA")
        .annotate(total_itens=Avg("quantidade"))
        .order_by("-total_itens")[:5]
    )

    graf_media_marca = {
        "labels": [i["produto__marca__nome_marca"] for i in media_itens_por_marca],
        "data": [i["total_itens"] for i in media_itens_por_marca],
    }

    #dados_grafico = PedidoItem.objects.filter(quantidade__gte=1)
    data_list = PedidoItem.objects.all()
    
     
    # Fim média itens por marca
  
    context = {
      
        # filtros
        # Novo 16/07/2026 - só mostra empresa do usuário logado.
        #"empresas": Loja.objects.filter(usuarios=request.user.profile).distinct(), 23/07/2026 testando "empresas":empresas mais antigo atual
        #"empresas": Loja.objects.all(),
        "fabricas": Fabrica.objects.all(),
        "marcas": Marca.objects.all(),
        "empresas": empresas, #certo também e fica em ordem alfabetica as empresas - novo 23/07/2026

       
        # cards
        "total_itens": total_itens,
        "total_empresas": total_empresas,
        "total_fabricas": total_fabricas,
        "total_marcas": total_marcas,

        # gráficos
        "graf_empresa": json.dumps(graf_empresa),
        "graf_media_empresa": json.dumps(graf_media_empresa),

        "graf_fabrica": json.dumps(graf_fabrica),
        "graf_media_fabrica": json.dumps(graf_media_fabrica),


        "graf_marca": json.dumps(graf_marca),
        "graf_media_marca": json.dumps(graf_media_marca),

        "graf_ranking": json.dumps(graf_ranking),

        'data_list': data_list,
        # Converte para JSON para o JS, se necessário
        'tem_dados_graficos': [item.quantidade for item in data_list],

        
        #"mais_defeito": mais_defeito,

        "ranking_produtos": ranking_produtos,
        "ranking_produtos_empresa": ranking_produtos_empresa,


    }

    return render(request, "dashboard.html", context)


#from django.http import JsonResponse


# 22/06/2026
import random
import string
from django.shortcuts import render
from django.contrib import messages

# Dicionário mapeando o nome amigável para o caminho de rede real (UNC) de cada máquina
# Substitua 'IP_OU_NOME_COMPUTADOR_01' pelo IP ou Nome da máquina onde está a zebra01
# Substitua 'NOME_COMPARTILHAMENTO_01' pelo nome que você deu ao compartilhar a impressora na rede
DICIONARIO_ZEBRAS = {
    "Zebra 01 (Computador A)": r"\\192.168.23.11\EtiquetasMicrovix",
    "Zebra 02 (Computador B)": r"\\192.168.23.87\EtiquetasMicrovix"
}

def pagina_impressao(request):
    from django.utils import timezone  # Recomendado para o Django pegar a hora certa do Brasil
    import zoneinfo  # Para fixar o fuso horário de Brasília    

    senha_gerada = ""
    fuso_brasilia = zoneinfo.ZoneInfo("America/Sao_Paulo")
    data_atual = timezone.now().astimezone(fuso_brasilia).strftime("%d/%m/%Y")

    # Envia os nomes amigáveis para o select do HTML
    lista_zebras = list(DICIONARIO_ZEBRAS.keys())

    if request.method == "POST":
        texto_input = request.POST.get('texto_senha', '').strip()
        zebra_selecionada = request.POST.get('zebra_selecionada') # Recebe o nome escolhido no HTML
        
        # Geração da senha
        if not texto_input:
            letras = ''.join(random.choices(string.ascii_uppercase, k=2))
            numeros = ''.join(random.choices(string.digits, k=4))
            senha_gerada = f"{letras}-{numeros}"
        else:
            senha_gerada = texto_input
            

        # Comandos EPL2 para a Zebra TLP 2844
        epl2_code = (
            "N\n"
            "R0, 0\n"
            "S2\n"
            "D13\n"
            "ZB\n"
            "A090,010,0,3,1,1,R,\"* FOR MEN *\"\n"
            # Código de barras (posição Y ajustada de 080 para 095 para dar espaço à data)
            f"B65,080,0,1,1,2,50,N,\"{senha_gerada}\"\n"
            # Nova linha: Imprime a data atualizada abaixo do cabeçalho
            # Ajuste as coordenadas (090,045) se precisar mover para cima/baixo ou lados
            f"A105,165,0,2,1,1,N,\"Gerado em.: {data_atual}\"\n"
            "P1\n"
        )


        # Esta funcionou sem data
        #epl2_code = (
        #    "N\n"
        #    "R0, 0\n"
        #    "S2\n"
        #    "D13\n" # força mais negrito 
        #    "ZB\n"
        #    "A090,010,0,3,1,1,R,\"* CASUAL *\"\n"
        #    # Alterado o tipo de '1C' para '1' para aceitar letras e símbolos (*). Altura mantida em 45.
        #    f"B65,080,0,1,1,2,45,N,\"{senha_gerada}\"\n"
        #    "P1\n"
        #)
 
        
        
        
           
        
      
        try:
            # 1. Valida se a impressora escolhida existe no nosso dicionário
            if zebra_selecionada not in DICIONARIO_ZEBRAS:
                raise Exception("A impressora selecionada é inválida.")

            # 2. Pega o caminho de rede direto (Ex: \\192.168.1.10\zebra01)
            caminho_rede_direto = DICIONARIO_ZEBRAS[zebra_selecionada]

            # 3. Abre o caminho de rede diretamente e escreve os dados puros (RAW)
            # O Windows aceita caminhos UNC diretamente na função open() do Python
            with open(caminho_rede_direto, "w", encoding="ascii") as porta_impressora:
                porta_impressora.write(epl2_code)
                
            messages.success(request, f"Senha '{senha_gerada}' enviada com sucesso para {zebra_selecionada}!")
            
        except Exception as e:
            messages.error(request, f"Erro ao enviar para a rede: {e}. Verifique se o caminho '{caminho_rede_direto}' está acessível e se a impressora está compartilhada.")

    return render(request, 'imprimir.html', {
        'senha_anterior': senha_gerada,
        'zebras': lista_zebras
    })




def gerar_senha_ajax(request):
    # Gera uma senha sequencial ou aleatória (Ex: TX-4921)
    letras = ''.join(random.choices(string.ascii_uppercase, k=2))
    numeros = ''.join(random.choices(string.digits, k=4))
    senha_gerada = f"{letras}-{numeros}"
    
    # Retorna a senha para o frontend processar
    return JsonResponse({'senha': senha_gerada})





# 21/08/2026 Relatório de produtos com defeito - teste ainda:
from dlancar.models import PedidoItem, Defeito
from dloja.models import Loja
from dfabrica.models import Fabrica
from dmarca.models import Marca

from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

#from datetime import datetime
from datetime import datetime, timedelta
from decimal import Decimal
from collections import OrderedDict

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
@login_required
def relatorio_defeitos_pdf(request):

    # ==========================================================
    # EMPRESAS PERMITIDAS PARA O USUÁRIO
    # ==========================================================

    if request.user.is_superuser:
        empresas_permitidas = Loja.objects.all().order_by("razaosocial")
    else:
        empresas_permitidas = request.user.profile.empresas.all().order_by(
            "razaosocial"
        )

    empresas_ids = list(
        empresas_permitidas.values_list("id", flat=True)
    )

    # ==========================================================
    # FILTROS
    # ==========================================================

    empresa_id = request.GET.get("empresa", "").strip()
    fabrica_id = request.GET.get("fabrica", "").strip()
    marca_id = request.GET.get("marca", "").strip()

    data_ini = request.GET.get("data_ini", "").strip()
    data_fim = request.GET.get("data_fim", "").strip()

    # ==========================================================
    # BUSCA SOMENTE PRODUTOS COM STATUS NA
    # ==========================================================

    itens = PedidoItem.objects.filter(
        status="NA"
    ).select_related(
        "produto",
        "produto__fabrica",
        "produto__marca",
        "empresa",
        "pedido",
        "pedido__empresa",
        "pedido__usuario",
    )

    # ==========================================================
    # SEGURANÇA:
    # USUÁRIO NORMAL SÓ PODE VER SUAS EMPRESAS
    # ==========================================================

    if not request.user.is_superuser:
        itens = itens.filter(
            empresa_id__in=empresas_ids
        )

    # ==========================================================
    # FILTRO EMPRESA
    # ==========================================================

    if empresa_id:

        if request.user.is_superuser:
            itens = itens.filter(
                empresa_id=empresa_id
            )
        else:
            if int(empresa_id) in empresas_ids:
                itens = itens.filter(
                    empresa_id=empresa_id
                )
            else:
                # Empresa não permitida
                itens = itens.none()

    # ==========================================================
    # FILTRO FÁBRICA
    # ==========================================================

    if fabrica_id:
        itens = itens.filter(
            produto__fabrica_id=fabrica_id
        )

    # ==========================================================
    # FILTRO MARCA
    # ==========================================================

    if marca_id:
        itens = itens.filter(
            produto__marca_id=marca_id
        )

    # ==========================================================
    # FILTRO DE DATAS
    # ==========================================================

    def converter_data(valor):
        """
        Aceita:
            YYYY-MM-DD
            DD/MM/YYYY
        """

        if not valor:
            return None

        try:
            return datetime.strptime(
                valor,
                "%Y-%m-%d"
            ).date()

        except ValueError:
            try:
                return datetime.strptime(
                    valor,
                    "%d/%m/%Y"
                ).date()

            except ValueError:
                return None

    # ==========================================================
    # DATA INICIAL
    # ==========================================================

    data_inicio = converter_data(data_ini)

    if data_inicio:

        itens = itens.filter(
            pedido__data_lancamento__gte=datetime.combine(
                data_inicio,
                datetime.min.time()
            )
        )

    # ==========================================================
    # DATA FINAL
    # ==========================================================

    data_final = converter_data(data_fim)

    if data_final:

        # Inclui o dia inteiro da data final
        data_final_exclusiva = data_final + timedelta(days=1)

        itens = itens.filter(
            pedido__data_lancamento__lt=datetime.combine(
                data_final_exclusiva,
                datetime.min.time()
            )
        )

    # ==========================================================
    # ORDENAÇÃO
    # ==========================================================

    itens = itens.order_by(
        "produto__marca__nome_marca",
        "produto__descricao",
        "produto__codprod",
    )

    # ==========================================================
    # RESPOSTA PDF
    # ==========================================================

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'inline; filename="relatorio_produtos_defeito.pdf"'
    )

    # ==========================================================
    # DOCUMENTO
    # ==========================================================

    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=10 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()

    titulo_style = ParagraphStyle(
        "TituloRelatorio",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    normal_style = ParagraphStyle(
        "NormalRelatorio",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
    )

    normal_bold = ParagraphStyle(
        "NormalBold",
        parent=normal_style,
        fontName="Helvetica-Bold",
    )

    direita = ParagraphStyle(
        "Direita",
        parent=normal_style,
        alignment=TA_RIGHT,
    )

    direita_bold = ParagraphStyle(
        "DireitaBold",
        parent=normal_bold,
        alignment=TA_RIGHT,
    )

    # ==========================================================
    # CABEÇALHO DO RELATÓRIO
    #
    # IMPORTANTE:
    # O cabeçalho completo (título + filtros + tabela) ficará
    # dentro da mesma Table. Assim o ReportLab consegue repetir
    # todas essas linhas automaticamente em todas as páginas.
    # ==========================================================

    elementos = []

    # ==========================================================
    # DESCRIÇÃO DOS FILTROS
    # ==========================================================

    if empresa_id:
        empresa_obj = Loja.objects.filter(
            id=empresa_id
        ).first()
        empresa_nome = (
            empresa_obj.razaosocial
            if empresa_obj
            else "Não informada"
        )
    else:
        empresa_nome = "Todas"

    if fabrica_id:
        fabrica_obj = Fabrica.objects.filter(
            id=fabrica_id
        ).first()
        fabrica_nome = (
            str(fabrica_obj)
            if fabrica_obj
            else "Não informada"
        )
    else:
        fabrica_nome = "Todas"

    if marca_id:
        marca_obj = Marca.objects.filter(
            id=marca_id
        ).first()
        marca_nome = (
            str(marca_obj)
            if marca_obj
            else "Não informada"
        )
    else:
        marca_nome = "Todas"

    data_ini_formatada = (
        datetime.strptime(
            data_ini,
            "%Y-%m-%d"
        ).strftime("%d/%m/%Y")
        if data_ini
        else "Todas"
    )

    data_fim_formatada = (
        datetime.strptime(
            data_fim,
            "%Y-%m-%d"
        ).strftime("%d/%m/%Y")
        if data_fim
        else "Todas"
    )

    data_geracao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    usuario_nome = (
        request.user.get_full_name()
        or request.user.username
    )

    # ==========================================================
    # LINHA DE TÍTULOS DA TABELA
    # ==========================================================

    cabecalho_tabela = [
        Paragraph("<b>Código</b>", normal_style),
        Paragraph("<b>Descrição</b>", normal_style),
        Paragraph("<b>Referência</b>", normal_style),
        Paragraph("<b>Fábrica</b>", normal_style),
        Paragraph("<b>Marca</b>", normal_style),
        Paragraph("<b>Qtde</b>", direita),
        Paragraph("<b>Preço Unit.</b>", direita),
        Paragraph("<b>Preço Total</b>", direita),
    ]

    # ==========================================================
    # CABEÇALHO COMPLETO QUE SERÁ REPETIDO EM TODAS AS PÁGINAS
    # ==========================================================

    cabecalho_relatorio = [
        [
            Paragraph(
                "RELATÓRIO DE PRODUTOS COM DEFEITO",
                titulo_style
            ),
            "",
            "",
            "",
            "",
            "",
            "",
            "",
        ],
        [
            Paragraph(
                f"<b>Empresa:</b> {empresa_nome}",
                normal_style
            ),
            "",
            "",
            "",
            Paragraph(
                f"<b>Gerado em:</b> {data_geracao}",
                normal_style
            ),
            "",
            "",
            "",
        ],
        [
            Paragraph(
                f"<b>Fábrica:</b> {fabrica_nome}",
                normal_style
            ),
            "",
            "",
            "",
            Paragraph(
                f"<b>Usuário:</b> {usuario_nome}",
                normal_style
            ),
            "",
            "",
            "",
        ],
        [
            Paragraph(
                f"<b>Marca:</b> {marca_nome}",
                normal_style
            ),
            "",
            "",
            "",
            Paragraph(
                f"<b>Período:</b> "
                f"{data_ini_formatada} até {data_fim_formatada}",
                normal_style
            ),
            "",
            "",
            "",
        ],
        cabecalho_tabela,
    ]

    # ==========================================================
    # AGRUPAMENTO POR MARCA
    # ==========================================================

    grupos = OrderedDict()

    for item in itens:

        marca = (
            str(item.produto.marca)
            if item.produto.marca
            else "Sem Marca"
        )

        if marca not in grupos:
            grupos[marca] = []

        grupos[marca].append(item)

    # ==========================================================
    # MONTAGEM DA TABELA
    # ==========================================================

    # As 5 primeiras linhas são o cabeçalho completo e serão
    # repetidas automaticamente pelo ReportLab em todas as páginas.
    dados = cabecalho_relatorio

    total_geral_quantidade = 0
    total_geral_valor = Decimal("0.00")

    # ==========================================================
    # PERCORRE CADA MARCA
    # ==========================================================

    for marca_nome_grupo, itens_marca in grupos.items():

        # ------------------------------------------------------
        # TOTAIS DA MARCA
        # ------------------------------------------------------

        total_marca_quantidade = 0
        total_marca_valor = Decimal("0.00")

        # ------------------------------------------------------
        # LISTA TODOS OS PRODUTOS DA MARCA
        # ------------------------------------------------------

        for item in itens_marca:

            produto = item.produto

            codigo = produto.codprod or ""
            descricao = produto.descricao or ""
            referencia = produto.referencia or ""

            fabrica = (
                str(produto.fabrica)
                if produto.fabrica
                else ""
            )

            marca = (
                str(produto.marca)
                if produto.marca
                else "Sem Marca"
            )

            quantidade = item.quantidade or 0
            preco = item.preco or Decimal("0.00")

            total_item = (
                Decimal(quantidade) * preco
            )

            # --------------------------------------------------
            # ACUMULA TOTAL DA MARCA
            # --------------------------------------------------

            total_marca_quantidade += quantidade
            total_marca_valor += total_item

            # --------------------------------------------------
            # ACUMULA TOTAL GERAL
            # --------------------------------------------------

            total_geral_quantidade += quantidade
            total_geral_valor += total_item

            # --------------------------------------------------
            # ADICIONA PRODUTO NA TABELA
            # --------------------------------------------------

            dados.append([
                Paragraph(
                    str(codigo),
                    normal_style
                ),

                Paragraph(
                    str(descricao),
                    normal_style
                ),

                Paragraph(
                    str(referencia),
                    normal_style
                ),

                Paragraph(
                    str(fabrica),
                    normal_style
                ),

                Paragraph(
                    str(marca),
                    normal_style
                ),

                Paragraph(
                    f"{quantidade:,}".replace(",", "."),
                    direita
                ),

                Paragraph(
                    f"R$ {preco:,.2f}"
                    .replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    direita
                ),

                Paragraph(
                    f"R$ {total_item:,.2f}"
                    .replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    direita
                ),
            ])

        # ======================================================
        # TOTAL DA MARCA
        #
        # IMPORTANTE:
        # ESTE BLOCO ESTÁ FORA DO FOR DOS PRODUTOS.
        # ======================================================

        valor_marca_formatado = (
            f"R$ {total_marca_valor:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

        dados.append([
            "",
            "",
            "",
            "",

            Paragraph(
                f"<b>Total da Marca: {marca_nome_grupo}</b>",
                normal_style
            ),

            Paragraph(
                f"<b>{total_marca_quantidade}</b>",
                direita_bold
            ),

            "",

            Paragraph(
                f"<b>{valor_marca_formatado}</b>",
                direita_bold
            ),
        ])

    # ==========================================================
    # TOTAL GERAL
    #
    # ESTE BLOCO SÓ EXECUTA DEPOIS DE TODAS AS MARCAS.
    # ==========================================================

    valor_geral_formatado = (
        f"R$ {total_geral_valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    dados.append([
        "",
        "",
        "",
        "",

        Paragraph(
            "<b>TOTAL GERAL =&gt;</b>",
            normal_style
        ),

        Paragraph(
            f"<b>{total_geral_quantidade}</b>",
            direita_bold
        ),

        "",

        Paragraph(
            f"<b>{valor_geral_formatado}</b>",
            direita_bold
        ),
    ])

    tabela = Table(
        dados,
        colWidths=[
            20 * mm,   # Código
            62 * mm,   # Descrição
            35 * mm,   # Referência
            45 * mm,   # Fábrica
            40 * mm,   # Marca
            18 * mm,   # Qtde
            28 * mm,   # Unitário
            30 * mm,   # Total
        ],
        # Repetir título + filtros + cabeçalho das colunas
        # em todas as páginas seguintes.
        repeatRows=5,
    )

    tabela.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            # ------------------------------------------------------
            # TÍTULO DO RELATÓRIO
            # ------------------------------------------------------
            ("SPAN", (0, 0), (7, 0)),
            ("ALIGN", (0, 0), (7, 0), "CENTER"),
            ("TOPPADDING", (0, 0), (7, 0), 2),
            ("BOTTOMPADDING", (0, 0), (7, 0), 4),

            # ------------------------------------------------------
            # INFORMAÇÕES DOS FILTROS / GERAÇÃO
            # ------------------------------------------------------
            ("SPAN", (0, 1), (3, 1)),
            ("SPAN", (4, 1), (7, 1)),
            ("SPAN", (0, 2), (3, 2)),
            ("SPAN", (4, 2), (7, 2)),
            ("SPAN", (0, 3), (3, 3)),
            ("SPAN", (4, 3), (7, 3)),

            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 1), (-1, 3), 1),
            ("BOTTOMPADDING", (0, 1), (-1, 3), 1),

            # ------------------------------------------------------
            # CABEÇALHO DAS COLUNAS
            # ------------------------------------------------------
            ("LINEBELOW", (0, 4), (-1, 4), 0.8, colors.black),
            ("LINEABOVE", (0, 4), (-1, 4), 0.8, colors.black),
            ("FONTNAME", (0, 4), (-1, 4), "Helvetica-Bold"),

            # Alinhamento das colunas numéricas.
            ("ALIGN", (5, 4), (-1, -1), "RIGHT"),

            # Espaçamento geral das linhas de dados.
            ("TOPPADDING", (0, 4), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 4), (-1, -1), 2),

            # ------------------------------------------------------
            # TOTAL GERAL
            # ------------------------------------------------------
            ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
            ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black),
            ("SPAN", (0, -1), (4, -1)),
        ])
    )

    elementos.append(tabela)

    # ==========================================================
    # SEM RESULTADOS
    # ==========================================================

    if not itens.exists():

        elementos = []

        elementos.append(
            Paragraph(
                "RELATÓRIO DE PRODUTOS COM DEFEITO",
                titulo_style
            )
        )

        elementos.append(Spacer(1, 15 * mm))

        elementos.append(
            Paragraph(
                "<b>Nenhum produto com status "
                "'NA - Na Loja' foi encontrado "
                "para os filtros informados.</b>",
                ParagraphStyle(
                    "SemDados",
                    parent=normal_style,
                    fontSize=11,
                    alignment=TA_CENTER,
                )
            )
        )

    # ==========================================================
    # RODAPÉ / NUMERAÇÃO
    # ==========================================================

    def rodape(canvas, doc):

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            7
        )

        canvas.drawRightString(
            landscape(A4)[0] - 10 * mm,
            7 * mm,
            f"Página {doc.page}"
        )

        canvas.restoreState()

    doc.build(
        elementos,
        onFirstPage=rodape,
        onLaterPages=rodape,
    )

    return response




'''
@login_required
def relatorio_defeitos_pdf(request):

    # ==========================================================
    # EMPRESAS PERMITIDAS PARA O USUÁRIO
    # ==========================================================

    if request.user.is_superuser:
        empresas_permitidas = Loja.objects.all().order_by("razaosocial")
    else:
        empresas_permitidas = request.user.profile.empresas.all().order_by(
            "razaosocial"
        )

    empresas_ids = list(
        empresas_permitidas.values_list("id", flat=True)
    )

    # ==========================================================
    # FILTROS
    # ==========================================================

    empresa_id = request.GET.get("empresa", "").strip()
    fabrica_id = request.GET.get("fabrica", "").strip()
    marca_id = request.GET.get("marca", "").strip()

    data_ini = request.GET.get("data_ini", "").strip()
    data_fim = request.GET.get("data_fim", "").strip()

    # ==========================================================
    # BUSCA SOMENTE PRODUTOS COM STATUS NA
    # ==========================================================

    itens = PedidoItem.objects.filter(
        status="NA"
    ).select_related(
        "produto",
        "produto__fabrica",
        "produto__marca",
        "empresa",
        "pedido",
        "pedido__empresa",
        "pedido__usuario",
    )

    # ==========================================================
    # SEGURANÇA:
    # USUÁRIO NORMAL SÓ PODE VER SUAS EMPRESAS
    # ==========================================================

    if not request.user.is_superuser:
        itens = itens.filter(
            empresa_id__in=empresas_ids
        )

    # ==========================================================
    # FILTRO EMPRESA
    # ==========================================================

    if empresa_id:

        if request.user.is_superuser:
            itens = itens.filter(
                empresa_id=empresa_id
            )
        else:
            if int(empresa_id) in empresas_ids:
                itens = itens.filter(
                    empresa_id=empresa_id
                )
            else:
                # Empresa não permitida
                itens = itens.none()

    # ==========================================================
    # FILTRO FÁBRICA
    # ==========================================================

    if fabrica_id:
        itens = itens.filter(
            produto__fabrica_id=fabrica_id
        )

    # ==========================================================
    # FILTRO MARCA
    # ==========================================================

    if marca_id:
        itens = itens.filter(
            produto__marca_id=marca_id
        )

    # ==========================================================
    # FILTRO DATA INICIAL
    #
    # data_lancamento está em Defeito
    # ==========================================================
# ==========================================================
# FILTRO DE DATAS
# ==========================================================

    def converter_data(valor):
        """
        Aceita:
            YYYY-MM-DD
            DD/MM/YYYY
        """

        if not valor:
            return None

        try:
            return datetime.strptime(
                valor,
                "%Y-%m-%d"
            ).date()

        except ValueError:
            try:
                return datetime.strptime(
                    valor,
                    "%d/%m/%Y"
                ).date()

            except ValueError:
                return None


    # ==========================================================
    # DATA INICIAL
    # ==========================================================

    data_inicio = converter_data(data_ini)

    if data_inicio:

        itens = itens.filter(
            pedido__data_lancamento__gte=datetime.combine(
                data_inicio,
                datetime.min.time()
            )
        )


    # ==========================================================
    # DATA FINAL
    # ==========================================================

    data_final = converter_data(data_fim)

    if data_final:

        # Inclui o dia inteiro da data final
        data_final_exclusiva = data_final + timedelta(days=1)

        itens = itens.filter(
            pedido__data_lancamento__lt=datetime.combine(
                data_final_exclusiva,
                datetime.min.time()
            )
        )
    # ==========================================================
    # ORDENAÇÃO
    # ==========================================================

    itens = itens.order_by(
        "produto__marca__nome_marca",
        "produto__descricao",
        "produto__codprod",
    )

    # ==========================================================
    # RESPOSTA PDF
    # ==========================================================

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'inline; filename="relatorio_produtos_defeito.pdf"'
    )

    # ==========================================================
    # DOCUMENTO
    # ==========================================================

    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=10 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()

    titulo_style = ParagraphStyle(
        "TituloRelatorio",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    normal_style = ParagraphStyle(
        "NormalRelatorio",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
    )

    normal_bold = ParagraphStyle(
        "NormalBold",
        parent=normal_style,
        fontName="Helvetica-Bold",
    )

    direita = ParagraphStyle(
        "Direita",
        parent=normal_style,
        alignment=TA_RIGHT,
    )

    direita_bold = ParagraphStyle(
        "DireitaBold",
        parent=normal_bold,
        alignment=TA_RIGHT,
    )

    # ==========================================================
    # CABEÇALHO
    # ==========================================================

    elementos = []

    elementos.append(
        Paragraph(
            "RELATÓRIO DE PRODUTOS COM DEFEITO",
            titulo_style
        )
    )

    # ==========================================================
    # DESCRIÇÃO DOS FILTROS
    # ==========================================================

    if empresa_id:
        empresa_obj = Loja.objects.filter(
            id=empresa_id
        ).first()
        empresa_nome = (
            empresa_obj.razaosocial
            if empresa_obj
            else "Não informada"
        )
    else:
        empresa_nome = "Todas"

    if fabrica_id:
        fabrica_obj = Fabrica.objects.filter(
            id=fabrica_id
        ).first()
        fabrica_nome = (
            str(fabrica_obj)
            if fabrica_obj
            else "Não informada"
        )
    else:
        fabrica_nome = "Todas"

    if marca_id:
        marca_obj = Marca.objects.filter(
            id=marca_id
        ).first()
        marca_nome = (
            str(marca_obj)
            if marca_obj
            else "Não informada"
        )
    else:
        marca_nome = "Todas"

    data_ini_formatada = (
        datetime.strptime(
            data_ini,
            "%Y-%m-%d"
        ).strftime("%d/%m/%Y")
        if data_ini
        else "Todas"
    )

    data_fim_formatada = (
        datetime.strptime(
            data_fim,
            "%Y-%m-%d"
        ).strftime("%d/%m/%Y")
        if data_fim
        else "Todas"
    )

    data_geracao = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    usuario_nome = (
        request.user.get_full_name()
        or request.user.username
    )

    cabecalho = [
        [
            Paragraph(
                f"<b>Empresa:</b> {empresa_nome}",
                normal_style
            ),
            Paragraph(
                f"<b>Gerado em:</b> {data_geracao}",
                normal_style
            ),
        ],
        [
            Paragraph(
                f"<b>Fábrica:</b> {fabrica_nome}",
                normal_style
            ),
            Paragraph(
                f"<b>Usuário:</b> {usuario_nome}",
                normal_style
            ),
        ],
        [
            Paragraph(
                f"<b>Marca:</b> {marca_nome}",
                normal_style
            ),
            Paragraph(
                f"<b>Período:</b> "
                f"{data_ini_formatada} até {data_fim_formatada}",
                normal_style
            ),
        ],
    ]

    tabela_cabecalho = Table(
        cabecalho,
        colWidths=[180 * mm, 80 * mm],
    )

    tabela_cabecalho.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ])
    )

    elementos.append(tabela_cabecalho)
    elementos.append(Spacer(1, 5 * mm))

    # ==========================================================
    # LINHA DE TÍTULOS
    # ==========================================================

    cabecalho_tabela = [
        Paragraph("<b>Código</b>", normal_style),
        Paragraph("<b>Descrição</b>", normal_style),
        Paragraph("<b>Referência</b>", normal_style),
        Paragraph("<b>Fábrica</b>", normal_style),
        Paragraph("<b>Marca</b>", normal_style),
        Paragraph("<b>Qtde</b>", direita),
        Paragraph("<b>Preço Unit.</b>", direita),
        Paragraph("<b>Preço Total</b>", direita),
    ]

    # ==========================================================
    # AGRUPAMENTO POR MARCA
    # ==========================================================

    grupos = OrderedDict()

    for item in itens:

        marca = (
            str(item.produto.marca)
            if item.produto.marca
            else "Sem Marca"
        )

        if marca not in grupos:
            grupos[marca] = []

        grupos[marca].append(item)

    # ==========================================================
    # MONTAGEM DA TABELA
    # ==========================================================


    dados = [cabecalho_tabela]

    total_geral_quantidade = 0
    total_geral_valor = Decimal("0.00")


    # ==========================================================
    # PERCORRE CADA MARCA
    # ==========================================================

    for marca_nome_grupo, itens_marca in grupos.items():

        # ------------------------------------------------------
        # TOTAIS DA MARCA
        # ------------------------------------------------------

        total_marca_quantidade = 0
        total_marca_valor = Decimal("0.00")


        # ------------------------------------------------------
        # LISTA TODOS OS PRODUTOS DA MARCA
        # ------------------------------------------------------

        for item in itens_marca:

            produto = item.produto

            codigo = produto.codprod or ""
            descricao = produto.descricao or ""
            referencia = produto.referencia or ""

            fabrica = (
                str(produto.fabrica)
                if produto.fabrica
                else ""
            )

            marca = (
                str(produto.marca)
                if produto.marca
                else "Sem Marca"
            )

            quantidade = item.quantidade or 0
            preco = item.preco or Decimal("0.00")

            total_item = (
                Decimal(quantidade) * preco
            )


            # --------------------------------------------------
            # ACUMULA TOTAL DA MARCA
            # --------------------------------------------------

            total_marca_quantidade += quantidade
            total_marca_valor += total_item


            # --------------------------------------------------
            # ACUMULA TOTAL GERAL
            # --------------------------------------------------

            total_geral_quantidade += quantidade
            total_geral_valor += total_item


            # --------------------------------------------------
            # ADICIONA PRODUTO NA TABELA
            # --------------------------------------------------

            dados.append([
                Paragraph(
                    str(codigo),
                    normal_style
                ),

                Paragraph(
                    str(descricao),
                    normal_style
                ),

                Paragraph(
                    str(referencia),
                    normal_style
                ),

                Paragraph(
                    str(fabrica),
                    normal_style
                ),

                Paragraph(
                    str(marca),
                    normal_style
                ),

                Paragraph(
                    f"{quantidade:,}".replace(",", "."),
                    direita
                ),

                Paragraph(
                    f"R$ {preco:,.2f}"
                    .replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    direita
                ),

                Paragraph(
                    f"R$ {total_item:,.2f}"
                    .replace(",", "X")
                    .replace(".", ",")
                    .replace("X", "."),
                    direita
                ),
            ])


        # ======================================================
        # TOTAL DA MARCA
        #
        # IMPORTANTE:
        # ESTE BLOCO ESTÁ FORA DO FOR DOS PRODUTOS.
        # ======================================================

        valor_marca_formatado = (
            f"R$ {total_marca_valor:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )


        dados.append([
            "",
            "",
            "",
            "",

            Paragraph(
                f"<b>Total da Marca: {marca_nome_grupo}</b>",
                normal_style
            ),

            Paragraph(
                f"<b>{total_marca_quantidade}</b>",
                direita_bold
            ),

            "",

            Paragraph(
                f"<b>{valor_marca_formatado}</b>",
                direita_bold
            ),
        ])


    # ==========================================================
    # TOTAL GERAL
    #
    # ESTE BLOCO SÓ EXECUTA DEPOIS DE TODAS AS MARCAS.
    # ==========================================================

    valor_geral_formatado = (
        f"R$ {total_geral_valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


    dados.append([
        "",
        "",
        "",
        "",

        Paragraph(
            "<b>TOTAL GERAL =&gt;</b>",
            normal_style
        ),

        Paragraph(
            f"<b>{total_geral_quantidade}</b>",
            direita_bold
        ),

        "",

        Paragraph(
            f"<b>{valor_geral_formatado}</b>",
            direita_bold
        ),
])
        
    tabela = Table(
        dados,
        colWidths=[
            20 * mm,   # Código
            62 * mm,   # Descrição
            35 * mm,   # Referência
            45 * mm,   # Fábrica
            40 * mm,   # Marca
            18 * mm,   # Qtde
            28 * mm,   # Unitário
            30 * mm,   # Total
        ],
        repeatRows=1,
    )

    tabela.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black),

            ("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ("ALIGN", (5, 1), (-1, -1), "RIGHT"),

            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),

            ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
            ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black),

            ("SPAN", (0, -1), (4, -1)),
        ])
    )

    elementos.append(tabela)

    # ==========================================================
    # SEM RESULTADOS
    # ==========================================================

    if not itens.exists():

        elementos = []

        elementos.append(
            Paragraph(
                "RELATÓRIO DE PRODUTOS COM DEFEITO",
                titulo_style
            )
        )

        elementos.append(Spacer(1, 15 * mm))

        elementos.append(
            Paragraph(
                "<b>Nenhum produto com status "
                "'NA - Na Loja' foi encontrado "
                "para os filtros informados.</b>",
                ParagraphStyle(
                    "SemDados",
                    parent=normal_style,
                    fontSize=11,
                    alignment=TA_CENTER,
                )
            )
        )

    # ==========================================================
    # RODAPÉ / NUMERAÇÃO
    # ==========================================================

    def rodape(canvas, doc):

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            7
        )

        canvas.drawRightString(
            landscape(A4)[0] - 10 * mm,
            7 * mm,
            f"Página {doc.page}"
        )

        canvas.restoreState()

    doc.build(
        elementos,
        onFirstPage=rodape,
        onLaterPages=rodape,
    )

    return response
'''