from django.db import models

class Fabrica(models.Model):
     STATE_CHOICES = ( 
     ('AC', 'Acre'), ('AL', 'Alagoas'), ('AP', 'Amapá'), 
     ('AM', 'Amazonas'), ('BA', 'Bahia'), ('CE', 'Ceará'), 
     ('DF', 'Distrito Federal'), ('ES', 'Espírito Santo'), 
     ('GO', 'Goiás'), ('MA', 'Maranhão'), ('MT', 'Mato Grosso'), 
     ('MS', 'Mato Grosso do Sul'), ('MG', 'Minas Gerais'), 
     ('PA', 'Pará'), ('PB', 'Paraíba'), ('PR', 'Paraná'), 
     ('PE', 'Pernambuco'), ('PI', 'Piauí'), ('RJ', 'Rio de Janeiro'),
     ('RN', 'Rio Grande do Norte'), ('RS', 'Rio Grande do Sul'), 
     ('RO', 'Rondônia'), ('RR', 'Roraima'), ('SC', 'Santa Catarina'), 
     ('SP', 'São Paulo'), ('SE', 'Sergipe'), ('TO', 'Tocantins')
)
     codfabrica = models.CharField(max_length=6, db_index=True)
     razaosocial = models.CharField(max_length=70)
     nomefantasia = models.CharField(max_length=65)
     cnpj_fabrica = models.CharField(max_length=18)
     ie_fabrica = models.CharField(max_length=14)
     cep_fabrica = models.CharField(max_length=10)
     endereco_fabrica = models.CharField(max_length=70)
     bairro_fabrica = models.CharField(max_length=60)
     cidade_fabrica = models.CharField(max_length=60)
     tel_fabrica = models.CharField(max_length=14)
     estado = models.CharField(max_length=2, choices=STATE_CHOICES)


     class Meta:
          ordering = ('razaosocial',)
          verbose_name = 'fabrica'
          verbose_name_plural ='fabricas'

     def __str__(self):
          return str(f"{self.razaosocial} - Código [{self.codfabrica}]")

