from django.urls import path
from . import views as v


urlpatterns = [
    path('listmotivo/', v.listmotivo, name='listmotivo'),
    path('cadmotivo/', v.cadmotivo, name='cadmotivo'),
]