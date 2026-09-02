from django.db import models

class Cores(models.Model):
     nome_cor = models.CharField(max_length=20)
     reservado1 = models.CharField(max_length=30)
     reservado2 = models.CharField(max_length=30)
     

     class Meta:
          ordering = ('id',)
          verbose_name = 'cor'
          verbose_name_plural ='cores'


     def __str__(self):
          return self.nome_cor
          #return str(f"ID-{self.id} - {self.nome_cor}")
