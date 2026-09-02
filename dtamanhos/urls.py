from django.urls import path
from . import views as v


urlpatterns = [
    path('listtam/', v.listtam, name='listtam'),
    path('cadtam/', v.cadtam, name='cadtam'),
    path('alttam/<int:id>', v.alttam, name='alttam'),
    path('excluitamanho/<int:id>', v.excluitamanho, name='excluitamanho'),

    path('importar/tamanhos/', v.importar_tamanho, name='importar_tamanho'),
         
]
   