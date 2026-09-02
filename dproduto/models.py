from django.db import models
from django.contrib.auth.models import User
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dcores.models import Cores
from dloja.models import Loja
from dtamanhos.models import Tamanho


class Produtos(models.Model):
     CHOICE_UNIDADE = (
        ('UN', 'Unidade'),
        ('PR', 'Par'),
        ('PC', 'Peca'),
        ('MT', 'Metro'),
        ('KG', 'Kilo'),
        ('CX', 'Caixa'),
        ('DZ', 'Duzia'),
        ('RL', 'Rolo'),
        ('PT', 'Pacote'),
        ('CT', 'Cartela'),
        ('G', 'Grama'),
        ('L', 'Litro'),
        ('m3', 'Metro cúbico'),
        ('ml', 'Mililitro')
    )
     empresa = models.ForeignKey(Loja, on_delete=models.DO_NOTHING, blank=True, null=True, db_index=True, db_constraint=False, related_name='produtos')
     codempresa = models.CharField(max_length=6, db_index=True)
     codprod = models.CharField(max_length=6, db_index=True)
     descricao = models.CharField(max_length=60)
     referencia = models.CharField(max_length=40, blank=True, null=True)
     data = models.DateField(auto_now_add=True)
     marca = models.ForeignKey(Marca, on_delete=models.CASCADE, blank=True, null=True, db_index=True, db_constraint=False)
     cor = models.ForeignKey(Cores, on_delete=models.CASCADE, blank=True, null=True, db_index=True, db_constraint=False)
     tamanho = models.ForeignKey(Tamanho, on_delete=models.CASCADE, blank=True, null=True, db_index=True, db_constraint=False)
     unidade = models.CharField(max_length=2, choices=CHOICE_UNIDADE, default='UN')
     fabrica = models.ForeignKey(Fabrica, on_delete=models.DO_NOTHING, blank=True, null=True, db_index=True, db_constraint=False)
     codfabrica = models.CharField(max_length=6)
     precoc = models.DecimalField(max_digits=10, decimal_places=2)
     precov = models.DecimalField(max_digits=10, decimal_places=2)
     estoque = models.IntegerField(blank=True, null=True)
     reservado = models.CharField(max_length=10)
     mostrar = models.BooleanField(default=True)
     #usuario = models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, db_constraint=False)
     usuario = models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, db_index=True, db_constraint=False) # Adicione db_index=True


     class Meta:
       verbose_name = 'Produto'
       verbose_name_plural = 'Produtos'

       indexes = [

        models.Index(fields=['codprod']),
        models.Index(fields=['descricao']),
        models.Index(fields=['empresa']),
        models.Index(fields=['marca']),
        models.Index(fields=['fabrica']),
        models.Index(fields=['mostrar']),

    ]


     def __str__(self):
            return str(f"Código: {self.codprod} - Descrição: {self.descricao}")
            #return str(f"ID-{self.id} - Código: {self.codprod} - Descrição: {self.descricao}")
     
