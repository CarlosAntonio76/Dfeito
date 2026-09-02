from django.urls import path
from . import views

urlpatterns = [
    path('criar/', views.criar_pedido, name='criar_pedido'),
    path('criado/', views.pedido_criado, name='pedido_criado'),
]
