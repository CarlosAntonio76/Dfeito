from django.db import models


# Motivo: Rasgou/Rasgado - Manchou/Manchado, etc...
class MotivoDefeito(models.Model):
    motivo = models.CharField(max_length=30)
    ativo = models.BooleanField(default=True)
    reservado = models.CharField(max_length=20)

    
    def __str__(self):
        return f"{self.id} - {self.motivo}"
