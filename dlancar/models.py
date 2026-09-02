from django.db import models
from django.contrib.auth.models import User
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dcores.models import Cores
from dproduto.models import Produtos
from dloja.models import Loja
from dmotivo.models import MotivoDefeito
from django.db.models import CASCADE
from datetime import date, datetime
from django.utils import timezone


# Novo em 10/07/2026
# Esta nova função gera o numero do pedido/controle automaticamente
# Ficando assim: DEV-1007-001
# Exemplo.: DEV ( Defeito ) 1007 ( dia e mês) 001 ( Numero do controle )

class Defeito(models.Model):
    # max_length aumentado para garantir que caiba o formato novo
    numero = models.CharField(max_length=30, unique=True, blank=True)
    data_lancamento = models.DateTimeField(default=timezone.now)
    empresa = models.ForeignKey(Loja, on_delete=models.DO_NOTHING, blank=False, null=False)
    usuario = models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)

    def __str__(self):
        return f"Pedido {self.numero} - {self.empresa} - ID {self.id}"

    @property
    def total(self):
        """Soma todos os subtotais dos itens do pedido"""
        return sum(item.subtotal for item in self.itens.all())
    
    def save(self, *args, **kwargs):
        if not self.numero:
            # Converte a data/hora armazenada para o horário local
            # antes de obter dia e mês.
            data_local = timezone.localtime(self.data_lancamento)

            # Ex.: 24/08 -> "2408"
            mes_ano = data_local.strftime("%d%m")
            prefixo = f"DEV-{mes_ano}-"

            # Busca o último defeito cadastrado para este dia/mês
            ultimo = Defeito.objects.filter(
                numero__startswith=prefixo
            ).order_by("-id").first()

            if ultimo:
                try:
                    ultimo_sequencial = int(ultimo.numero.split("-")[-1])
                    novo_numero = ultimo_sequencial + 1
                except (ValueError, IndexError):
                    novo_numero = 1
            else:
                novo_numero = 1

            self.numero = f"{prefixo}{str(novo_numero).zfill(3)}"

        super().save(*args, **kwargs)


# Nova tabela criada em 08/08/2026 para marcar status com "EV" Enviado para fábrica.
# Novo modelo para controlar as Notas Fiscais e Envios para a Fábrica
class EnvioFabrica(models.Model):
    numero_nota = models.CharField(max_length=50, verbose_name="Número da Nota Fiscal")
    data_envio = models.DateField(default=timezone.now, verbose_name="Data do Envio")
    data_cadastro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"NF {self.numero_nota} - {self.data_envio.strftime('%d/%m/%Y')}"



class PedidoItem(models.Model):
	CHOICE_STATUS = (
		('NA', 'Na Loja'),
		('EV', 'Enviado'),
		('BX', 'Baixado')	
	)
	pedido = models.ForeignKey(Defeito, related_name="itens", on_delete=models.CASCADE)
	empresa = models.ForeignKey(Loja, on_delete=models.DO_NOTHING, blank=False, null=False)
	produto = models.ForeignKey(Produtos, on_delete=models.PROTECT, related_name='defeitos', db_index=True)
	quantidade = models.PositiveIntegerField(default=1)
	preco = models.DecimalField(max_digits=10, decimal_places=2)
	status = models.CharField(max_length=2, choices=CHOICE_STATUS, default='NA', blank=True, null=True)
	motivo = models.ForeignKey(MotivoDefeito, on_delete=models.CASCADE)
	envio_fabrica = models.ForeignKey(EnvioFabrica, on_delete=models.SET_NULL, blank=True, null=True, related_name="itens_enviados")


	@property
	def subtotal(self):
		"""Calcula subtotal do item (quantidade × preço)"""
		return self.quantidade * self.preco
	
	def save(self, *args, **kwargs):
		# AQUI ESTÁ A LÓGICA: Busca a empresa do produto e grava no item
		if not self.empresa:
			self.empresa = self.produto.empresa
		super().save(*args, **kwargs) # Salva o objeto



	def __str__(self):
		return f"{self.pedido} - {self.empresa.razaosocial} - {self.produto} ({self.quantidade} x {self.preco})"



