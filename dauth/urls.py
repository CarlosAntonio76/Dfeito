from django.urls import path
from . import views as v


urlpatterns = [
    path('logar/', v.logar, name='logar'),
    path('cadusuario/', v.cadusuario, name='cadusuario'),
    path('alterausuario/', v.alterausuario, name='alterausuario'),
    path('listusuarios/', v.listusuarios, name='listusuarios'),
    #path('sair/', v.sair, name='sair'),
    path('sair/', v.sair, name='sair'),
]
   
