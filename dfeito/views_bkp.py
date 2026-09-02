from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from dproduto.models import Produtos
from dlancar.models import PedidoItem
from dloja.models import Loja
from dfabrica.models import Fabrica
from dmarca.models import Marca
from django.db.models import Count
from django.db.models import Q




# views.py
#@login_required()
def dashboard(request):
    template_name = 'dashboard_itens.html'
    # -------------------------
    # FILTROS
    # -------------------------
    empresa_id = request.GET.get('empresa')
    fabrica_id = request.GET.get('fabrica')
    marca_id = request.GET.get('marca')
    data_ini = request.GET.get('data_ini')
    data_fim = request.GET.get('data_fim')

    filtros = Q()

    if empresa_id and empresa_id != "":
        filtros &= Q(pedido__empresa_id=empresa_id)

    if fabrica_id and fabrica_id != "":
        filtros &= Q(produto__fabrica_id=fabrica_id)

    if marca_id and marca_id != "":
        filtros &= Q(produto__marca_id=marca_id)

    if data_ini and data_ini != "":
        filtros &= Q(pedido__data_lancamento__gte=data_ini)

    if data_fim and data_fim != "":
        filtros &= Q(pedido__data_lancamento__lte=data_fim)

    queryset = PedidoItem.objects.filter(filtros)

    # -------------------------
    # GRÁFICOS
    # -------------------------

    # Itens por empresa
    itens_empresa = (
        queryset
        .values('pedido__empresa__razaosocial')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    labels_empresa = [i['pedido__empresa__razaosocial'] for i in itens_empresa]
    valores_empresa = [i['total'] for i in itens_empresa]

    # Itens por fábrica (TOP 5)
    itens_fabrica = (
        queryset
        .values('produto__fabrica__razaosocial')
        .annotate(total=Count('id'))
        .order_by('-total')[:5]
    )
    labels_fabrica = [i['produto__fabrica__razaosocial'] for i in itens_fabrica]
    valores_fabrica = [i['total'] for i in itens_fabrica]

    # Itens por marca (TOP 5)
    itens_marca = (
        queryset
        .values('produto__marca__nome_marca')
        .annotate(total=Count('id'))
        .order_by('-total')[:5]
    )
    labels_marca = [i['produto__marca__nome_marca'] for i in itens_marca]
    valores_marca = [i['total'] for i in itens_marca]

    # Dados para popular selects
    contexto = {
        'labels_empresa': labels_empresa,
        'valores_empresa': valores_empresa,
        
        'labels_fabrica': labels_fabrica,
        'valores_fabrica': valores_fabrica,
        
        'labels_marca': labels_marca,
        'valores_marca': valores_marca,

        'empresas': Loja.objects.all(),
        'fabricas': Fabrica.objects.all(),
        'marcas': Marca.objects.all(),
        
        'empresa_id': empresa_id,
        'fabrica_id': fabrica_id,
        'marca_id': marca_id,
        'data_ini': data_ini,
        'data_fim': data_fim,
    }

    return render(request, template_name, contexto)




'''
# views.py
#@login_required()
def dashboard(request):
    template_name = 'dashboard_itens.html'
    # --- Itens por Empresa ---
    itens_empresa = (
        PedidoItem.objects
        .values('pedido__empresa__razaosocial')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    labels_empresa = [i['pedido__empresa__razaosocial'] for i in itens_empresa]
    valores_empresa = [i['total'] for i in itens_empresa]

    # --- Itens por Fábrica ---
    itens_fabrica = (
        PedidoItem.objects
        .values('produto__fabrica__razaosocial')
        .annotate(total=Count('id'))
        .order_by('-total')[:5]   # <<< LIMITE DE 5
    )
    labels_fabrica = [i['produto__fabrica__razaosocial'] for i in itens_fabrica]
    valores_fabrica = [i['total'] for i in itens_fabrica]

    # --- Itens por Marca ---
    itens_marca = (
        PedidoItem.objects
        .values('produto__marca__nome_marca')
        .annotate(total=Count('id'))
        .order_by('-total')[:5]   # <<< LIMITE DE 5
    )
    labels_marca = [i['produto__marca__nome_marca'] for i in itens_marca]
    valores_marca = [i['total'] for i in itens_marca]

    contexto = {
        'labels_empresa': labels_empresa,
        'valores_empresa': valores_empresa,

        'labels_fabrica': labels_fabrica,
        'valores_fabrica': valores_fabrica,

        'labels_marca': labels_marca,
        'valores_marca': valores_marca,
    }

    return render(request, template_name, contexto)



'''