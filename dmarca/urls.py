from django.urls import path
from . import views as v


urlpatterns = [
    path('listmarca/', v.listmarca, name='listmarca'),
    path('cadmarcas/', v.cadmarcas, name='cadmarcas'),
    path('altmarcas/<int:id>', v.altmarcas, name='altmarcas'),
    path('excluimarca/<int:id>', v.excluimarca, name='excluimarca'),

    path('importar/marcas/', v.importar_marca, name='importar_marca'),

]