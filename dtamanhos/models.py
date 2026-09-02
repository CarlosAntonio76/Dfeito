from django.db import models

class Tamanho(models.Model):
     tamanho = models.CharField(max_length=3)
     reservado1 = models.CharField(max_length=30)
     

     class Meta:
          ordering = ('id',)
          verbose_name = 'tamanho'
          verbose_name_plural ='tamanhos'


     def __str__(self):
          return self.tamanho
          #return str(f"ID-{self.id} - {self.tamanho}")

