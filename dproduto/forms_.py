# SeuApp/forms.py

from django import forms
from django.core.exceptions import ValidationError
from .models import Produtos, Marca, Cores, Tamanho, Fabrica, User
from dloja.models import Loja

class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produtos
        fields = '__all__'
        exclude = ['mostrar', 'usuario',]
        labels = {
            'empresa': 'Empresa',
            'codprod': 'Código Produto',
            'precoc': 'Preço Custo',
            'precov': 'Preço Venda',
        }
        widgets = {
            # Bootstrap requires specific classes and input types for styling/functionality
            'data': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'empresa': forms.Select(attrs={'class': 'form-control'}),
            'codprod': forms.TextInput(attrs={'class': 'form-control'}),
            'descricao': forms.TextInput(attrs={'class': 'form-control'}),
            'referencia': forms.TextInput(attrs={'class': 'form-control'}),
            'unidade': forms.Select(attrs={'class': 'form-control'}),
            'precoc': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'precov': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'estoque': forms.NumberInput(attrs={'class': 'form-control'}),
            'reservado': forms.TextInput(attrs={'class': 'form-control'}),
            'mostrar': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            # Campos ForeignKey também precisam da classe form-control para estilização básica
            'marca': forms.Select(attrs={'class': 'form-control'}),
            'cor': forms.Select(attrs={'class': 'form-control'}),
            'tamanho': forms.Select(attrs={'class': 'form-control'}),
            'fabrica': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        codprod = cleaned_data.get('codprod')
        descricao = cleaned_data.get('descricao')
        
        # Define a lógica de validação de duplicidade. 
        # Vamos verificar se já existe o código do produto cadastrado.
        if codprod:
            # Inicia uma busca por produtos existentes
            queryset = Produtos.objects.filter(codprod=codprod)
            
            # Se estiver editando um produto existente, exclua-o da verificação de duplicidade
            if self.instance and self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
                
            if queryset.exists():
                raise ValidationError(
                    "Este produto (código e descrição) já está cadastrado.",
                    code='produto_duplicado'
                )
        return cleaned_data





'''
# Funcionando - 21/05/2026
# Define a lógica de validação de duplicidade. 
        # Vamos verificar se já existe um produto com o mesmo codprod E a mesma descrição.
        if codprod and descricao:
            # Inicia uma busca por produtos existentes
            queryset = Produtos.objects.filter(codprod=codprod, descricao=descricao)
            
            # Se estiver editando um produto existente, exclua-o da verificação de duplicidade
            if self.instance and self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
                
            if queryset.exists():
                raise ValidationError(
                    "Este produto (código e descrição) já está cadastrado.",
                    code='produto_duplicado'
                )
        return cleaned_data
'''