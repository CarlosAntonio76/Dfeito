from django import forms
from django.forms import modelformset_factory
from .models import Pedido, ItemPedido, Produto

class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = []

class ItemPedidoForm(forms.ModelForm):
    class Meta:
        model = ItemPedido
        fields = ['produto', 'quantidade']
        widgets = {
            'produto': forms.Select(attrs={'class': 'form-control produto-select'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control quantidade-input', 'min': 1}),
        }

ItemPedidoFormSet = modelformset_factory(ItemPedido, form=ItemPedidoForm, extra=0, can_delete=True)
