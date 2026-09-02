from django.db import models


class Loja(models.Model):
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
     codempresa = models.CharField(max_length=2, unique=True) 
     razaosocial = models.CharField(max_length=40)
     nomefantasia = models.CharField(max_length=30)
     cnpj_loja = models.CharField(max_length=18, unique=True) 
     ie_loja = models.CharField(max_length=14, blank=True, null=True) # Adicionado IE
     cep_loja = models.CharField(max_length=10)
     endereco_loja = models.CharField(max_length=40)
     bairro_loja = models.CharField(max_length=30)
     cidade_loja = models.CharField(max_length=20)
     estado = models.CharField(max_length=2, choices=STATE_CHOICES, default='MG')
     

     class Meta:
          ordering = ('codempresa',)
          verbose_name = 'loja'
          verbose_name_plural ='lojas'
     

     def __str__(self):
          return str(f"{self.codempresa} - {self.razaosocial}")
          #return self.razaosocial
    

class EnderecoCEP(models.Model):
     cep = models.CharField("CEP", unique=True, max_length=8)
     logradouro = models.CharField("Logradouro", max_length=255, blank=True)
     bairro = models.CharField("Bairro", max_length=255, blank=True)
     localidade = models.CharField("Cidade", max_length=255)
     uf = models.CharField("Estado", max_length=255)

     def __str__(self):
          return f"{self.cep} - {self.localidade}"

