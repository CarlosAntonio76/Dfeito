from django.db import models

class Marca(models.Model):
     nome_marca = models.CharField(max_length=20)
     reservado1 = models.CharField(max_length=30)
     reservado2 = models.CharField(max_length=30)
     

     class Meta:
          ordering = ('id',)
          verbose_name = 'marca'
          verbose_name_plural ='marcas'


     def __str__(self):
          return str(f"{self.id} - Nome: {self.nome_marca}")
          #return str(f"{self.nome_marca} - Código [{self.id}]")


