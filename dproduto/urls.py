from django.urls import path
from . import views as v


urlpatterns = [
    path('listproduto/', v.listproduto, name='listproduto'),
    #path('cadproduto/', v.cadproduto, name='cadproduto'),
    path('cadastro/produto/', v.cadastro_produto, name='cadastro_produto'),
 
    path('cadastro/produto/importar', v.importar_excel, name='importar_excel'),
    #path('cadastro/produto/importar2', v.importar_produtos_excel, name='importar_produtos'),
    path('cadastro/produto/importar3', v.importar_produtos_excel2, name='importar_produtos2'),

    path("validar-produto/",
    v.validar_produto,
    name="validar_produto"),
    
    path("validar-descricao/",
    v.validar_descricao,
    name="validar_descricao"),
    
    
    
    path(
    'produto/<int:pk>/',
    v.detalhe_produto,
    name='detalhe_produto'
),
    

]