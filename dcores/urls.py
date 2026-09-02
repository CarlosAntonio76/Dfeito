from django.urls import path
from . import views as v


urlpatterns = [
    path('listcores/', v.listcores, name='listcores'),
    path('cadcores/', v.cadcores, name='cadcores'),
    path('altcores/<int:id>', v.altcores, name='altcores'),
    path('excluicores/<int:id>', v.excluicores, name='excluicores'),

    path('cor/importar', v.importar_cor, name='importar_cor'),


    

]
   
