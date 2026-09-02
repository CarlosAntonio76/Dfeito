from django import forms
from django.core.exceptions import ValidationError
from .models import Produtos, Marca, Cores, Tamanho, Fabrica, User
from dloja.models import Loja


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produtos
        fields = '__all__'
        labels = {
            'empresa': 'Empresa',
            'codprod': 'Código Produto',
            'precoc': 'Preço Custo',
            'precov': 'Preço Venda',
        }

        widgets = {
            'empresa': forms.Select(attrs={'class':'form-select'}),
            'marca': forms.Select(attrs={'class':'form-select'}),
            'cor': forms.Select(attrs={'class':'form-select'}),
            'tamanho': forms.Select(attrs={'class':'form-select'}),
            'fabrica': forms.Select(attrs={'class':'form-select'}),
            'unidade': forms.Select(attrs={'class':'form-select'}),
            'mostrar': forms.CheckboxInput(attrs={'class': 'form-check-input'}), 

            'codprod': forms.TextInput(attrs={'class':'form-control'}),
            'descricao': forms.TextInput(attrs={'class':'form-control'}),
            'referencia': forms.TextInput(attrs={'class':'form-control'}),
            'precoc': forms.NumberInput(attrs={'class':'form-control'}),
            'precov': forms.NumberInput(attrs={'class':'form-control'}),
            'estoque': forms.NumberInput(attrs={'class':'form-control'}),
            'reservado': forms.TextInput(attrs={'class':'form-control'}),
        }


