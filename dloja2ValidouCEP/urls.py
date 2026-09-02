from django.urls import path
from . import views as v


urlpatterns = [
    path('listloja/', v.listloja, name='listloja'),
    path('cadloja/', v.cadloja, name='cadloja'),
    # 19/08/2026
    path('cadloja/', v.cadastro_loja, name='cadastro_loja'),
    path('altloja/<int:id>', v.altloja, name='altloja'),
    path('<int:pk>/', v.detalhe_loja, name='detalhe_loja'),
    path('excluiloja/<int:id>', v.excluiloja, name='excluiloja'),
        
    path('api/valida-codigo/', v.valida_codigo_api, name='valida_codigo_api'),
    path('api/valida-cnpj/', v.valida_cnpj_api, name='valida_cnpj_api'),
   # path('api/consulta-cep/', v.consulta_cep_api, name='consulta_cep_api'),
    path('valida-cep/', v.consulta_cep_api, name='consulta_cep_api'),
    # URL CORRIGIDA: Adicionado o /ws/ obrigatório da API ViaCEP
        
    #path('buscar-cep/', v.buscar_cep, name='buscar_cep'),
    path('verificar-codempresa/', v.verificar_codempresa, name='verificar_codempresa'),
    path('buscar-cep-loja/', v.buscar_cep_loja_seguro, name='buscar_cep_loja_seguro'),
    #path('buscar-cep/', v.buscar_cep, name='buscar_cep'),
    
    path('buscar-cep/', v.buscar_cep_local, name='buscar_cep_local'),




]
   
