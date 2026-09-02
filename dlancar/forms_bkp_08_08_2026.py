from django import forms
from django.forms import inlineformset_factory
from .models import Defeito, PedidoItem, Produtos

from django.utils import timezone
from datetime import datetime, time


# ==============================================================================
# 1. FORMULÁRIO DO PEDIDO PRINCIPAL (CABEÇALHO)
# ==============================================================================
class PedidoForm(forms.ModelForm):
    class Meta:
        model = Defeito
        fields = ["empresa", "data_lancamento", "usuario"]
        widgets = {
            "empresa": forms.Select(attrs={"class": "form-control", "id": "id_empresa"}),
            'data_lancamento': forms.HiddenInput(),  # controlado pela view/template
            #"data_lancamento": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "usuario": forms.HiddenInput(),
        }

           
class PedidoItemForm(forms.ModelForm):
    class Meta:
        model = PedidoItem
        fields = ['produto', 'quantidade', 'preco', 'motivo']
        widgets = {
            # MODIFICADO: Força o Django a renderizar como um input de texto leve em vez de um select pesado de 50k itens
            'produto': forms.TextInput(attrs={'class': 'form-control select2-produtos-dinamico'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control campo-quantidade', 'min': '1'}),
            'preco': forms.TextInput(attrs={'class': 'form-control campo-preco'}),
            'motivo': forms.Select(attrs={'class': 'form-control form-select'}),
        }

        
        def __init__(self, *args, **kwargs):
            self.empresa = kwargs.pop("empresa", None)
            super().__init__(*args, **kwargs)
            
            # Se por algum motivo self.empresa ainda for nula, tenta buscar da instância do pedido
            if not self.empresa and self.instance and getattr(self.instance, 'pedido', None):
                self.empresa = getattr(self.instance.pedido, 'empresa', None)
            
            # 1. Se for o envio dos dados (POST), captura o ID do produto enviado para validar com sucesso
            if args and isinstance(args, dict) or 'data' in kwargs:
                data = args if args else kwargs['data']
                prefix = self.prefix if self.prefix else ''
                
                campo_produto_name = f"{prefix}-produto" if prefix else "produto"
                produto_id = data.get(campo_produto_name)
                
                if produto_id and produto_id != "":
                    # Permite a validação apenas do produto selecionado pelo usuário
                    self.fields['produto'].queryset = Produtos.objects.filter(pk=produto_id)
                else:
                    self.fields['produto'].queryset = Produtos.objects.none()
                    
            # 2. Se for o carregamento inicial da alteração (GET), mantém o produto vindo do banco selecionado
            elif self.instance and self.instance.pk and getattr(self.instance, 'produto', None):
                self.fields['produto'].queryset = Produtos.objects.filter(pk=self.instance.produto.pk)
                
            # 3. Se for uma linha nova limpa, começa vazia e ultra rápida
            else:
                self.fields['produto'].queryset = Produtos.objects.none()

    
    def save(self, commit=True):
        item = super().save(commit=False)
        item.empresa = item.produto.empresa 
        if commit:
            item.save()
        return item

    def clean_quantidade(self):
        qtd = self.cleaned_data.get('quantidade')
        if qtd is None or qtd <= 0:
            raise forms.ValidationError("A quantidade deve ser maior que zero.")
        return qtd
    
    def clean_produto(self):
        produto = self.cleaned_data.get("produto")
        
        # Busca a empresa de forma dinâmica olhando para o formulário pai (Pedido)
        empresa_selecionada = None
        if hasattr(self, 'formset') and self.formset.instance:
            empresa_selecionada = getattr(self.formset.instance, 'empresa', None)
        
        # Se não achou no formset, tenta buscar do atributo local herdado da view
        if not empresa_selecionada:
            empresa_selecionada = getattr(self, 'empresa', None)

        if produto and empresa_selecionada:
            if produto.empresa_id != empresa_selecionada.id:
                raise forms.ValidationError(
                    "Este produto não pertence à empresa selecionada."
                )
                
        return produto


    #def clean_produto(self):
    #    produto = self.cleaned_data.get("produto")
    #    if produto and self.empresa:
    #        if produto.empresa_id != self.empresa.id:
    #            raise forms.ValidationError(
    #                "Este produto não pertence à empresa selecionada."
    #            )
    #    return produto

PedidoItemFormSet = inlineformset_factory(
    Defeito, PedidoItem,
    form=PedidoItemForm,
    extra=1, # Mudei para 1 para aparecer uma linha em branco ao carregar, ajuste se preferir 0
    can_delete=True
)
