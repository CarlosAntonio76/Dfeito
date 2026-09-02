from django.db import models
from django.contrib.auth.models import User
from dloja.models import Loja

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    empresas = models.ManyToManyField(Loja, blank=True, related_name='usuarios')

    nfalhas = models.IntegerField(default=0)
    reservado = models.TextField(blank=True)
    reservado2 = models.CharField(max_length=100)
    # Outros campos do perfil como, data nascimento...

    def __str__(self):
        return self.user.username
    