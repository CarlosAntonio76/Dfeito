from django.urls import path
from . import views as v

app_name = 'dfabrica'

urlpatterns = [
	#path('listfabrica/', v.listfabrica, name='listfabrica'),
	#path('cadfabrica/', v.cadfabrica, name='cadfabrica'),
	#path('altfabrica/<int:id>', v.altfabrica, name='altfabrica'),
    #path('<int:pk>/', v.detalhe_fabrica, name='detalhe_fabrica'),
	#path('excluifabrica/<int:id>', v.excluifabrica, name='excluifabrica'),
    #path('relatorio/vendas/pdf/', v.sales_report_pdf, name='relatorio_vendas_pdf'),
    
	path('listfabrica/', v.lista_fabricas, name='listfabrica'),
	path("fabricas/novo/", v.cadastrar_fabrica, name="cadastrar_fabrica"),
    path("mensagem-cep-invalido/", v.mensagem_cep_invalido, name="mensagem_cep_invalido"),
    
    path('fabricas/importar', v.importar_fabrica, name='importar_fabrica'),


]
