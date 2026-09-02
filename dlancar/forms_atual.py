from django import forms
#from dlancar.models import Defeito, Itensdefeito
from dproduto.models import Produtos
from dmotivo.models import MotivoDefeito
from django.forms import inlineformset_factory
from django.forms.widgets import DateTimeInput


from django import forms
from django.forms import inlineformset_factory
from .models import Defeito, PedidoItem
from dloja.models import Loja
from django.core.exceptions import ValidationError



class PedidoForm(forms.ModelForm):
    required_css_class = 'required'
    
    class Meta:
        model = Defeito
        fields = ['empresa', 'data_lancamento', 'usuario']
        widgets = {
            'empresa': forms.Select(attrs={'class': 'form-control'}),
            'data_lancamento': forms.HiddenInput(),  # controlado pela view/template
            'usuario': forms.HiddenInput(),  # setado automaticamente
        }

 

class PedidoItemForm(forms.ModelForm):
    class Meta:
        model = PedidoItem
        fields = ["produto", "quantidade", "preco", "motivo", "status"]
        widgets = {
            "preco": forms.NumberInput(attrs={"step": "0.01"}),
            "quantidade": forms.NumberInput(attrs={"class": "form-control", "min": "1", "value": "1"}),
        }

    # Novo 29/01/2026
    def save(self, commit=True):
        item = super().save(commit=False)
        item.empresa = item.produto.empresa # Define a empresa antes de salvar
        if commit:
            item.save()
        return item
    

    def clean_quantidade(self):
        qtd = self.cleaned_data.get('quantidade')
        if qtd is None or qtd <= 0:
            raise forms.ValidationError("A quantidade deve ser maior que zero.")
        return qtd
    

    # Novo teste 17/01/2026
    def __init__(self, *args, **kwargs):
        self.empresa = kwargs.pop("empresa", None)
        super().__init__(*args, **kwargs)


    def clean_produto(self):
        produto = self.cleaned_data.get("produto")

        if produto and self.empresa:
            if produto.empresa_id != self.empresa.id:
                raise forms.ValidationError(
                    "Este produto não pertence à empresa selecionada."
                )

        return produto
    

PedidoItemFormSet = inlineformset_factory(
    Defeito, PedidoItem,
    form=PedidoItemForm,
    extra=0,
    can_delete=True
)



