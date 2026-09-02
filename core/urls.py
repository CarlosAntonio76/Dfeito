from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('dauth.urls')),
    path('cadlj/', include('dloja.urls')),
    path('cadfab/', include('dfabrica.urls')),
    path('cadmarc/', include('dmarca.urls')),
    path('cadprod/', include('dproduto.urls')),
    path('cadcor/', include('dcores.urls')),
    path('cadtam/', include('dtamanhos.urls')),

    path("pedidos/", include("dlancar.urls")),
    
    #path('lancar/', include('dlancar.urls')),
    path('', include('dfeito.urls')),

]
