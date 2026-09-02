from xml.dom.minidom import Document
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from .import views as v


urlpatterns = [
    path('', v.dashboard, name='dashboard'),
    path('dashboard/', v.dashboard, name='dashboard'), 
    #path('', v.dashboard2, name='dashboard'),
    #path('dashboard/', v.dashboard2, name='dashboard'), 
    
    # para testes vários usuarios 19/06/2026
    #path('dashboard/', v.dashboard2, name='dashboard'),
    path('alternar-empresa/<int:empresa_id>/', v.alternar_empresa, name='alternar_empresa'),
    
    path('imprimir/', v.pagina_impressao, name='pagina_impressao'),
    path('gerar-senha-ajax/', v.gerar_senha_ajax, name='gerar_senha_ajax'),

    # 22/08/2026 novo relatório em PDF
    path(
        "relatorio-defeitos-pdf/",
        v.relatorio_defeitos_pdf,
        name="relatorio_defeitos_pdf",
    ),
]
    