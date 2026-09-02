from django.urls import path
from django.shortcuts import render
from . import views as v


app_name = 'dlancar'


urlpatterns = [
    path('listdefeito', v.listdefeito, name='listdefeito'),

    path("novo/", v.criar_pedido, name="criar_pedido"),
    # Novo em 08/08/2026: Registro de envio de produtos para a fábrica com Nota Fiscal
    path('envio-fabrica/', v.registrar_envio_fabrica, name='registrar_envio_fabrica'),

    path('pedidos/<int:pk>/editar/', v.editar_pedido, name='editar_pedido'),
   
    path("criar_motivo_ajax/", v.criar_motivo_ajax, name="criar_motivo_ajax"),


    path("<int:pk>/", v.pedido_detalhe, name="pedido_detalhe"),

    path("relatorio-itens/", v.relatorio_defeitos, name="relatorio_itens_pedidos"), 

    path('relatorio-filtro/', v.relatorio_filtro_view, name='relatorio_filtro'),
    path('relatorio-pdf/', v.relatorio_defeitos, name='relatorio_pedidos_pdf'),
    
    
    path('relatorio/defeito/pdf/', v.relatorio_defeitos, name='relatorio_defeito_pdf'),
    
    path('buscar-produtos-ajax/', v.buscar_produtos_ajax, name='buscar_produtos_ajax'),
    

    
    # 01/07/2026 relatorio em PDF html
    path('pedidos/<int:pk>/pdf/', v.exportar_defeito_pdf, name='exportar_defeito_pdf'),
    
    # 11/07/2026 testando
    path('listar/', v.lista_defeitos, name='lista_defeitos'),
    path('pedidos/dashboard/', v.dashboard_defeitos, name='dashboard_defeitos'),
  
    path(  "localizar-pedido/", v.localizar_pedido, name="localizar_pedido"),
    
]
    
    
