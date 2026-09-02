import re
from django import forms
from django.core.exceptions import ValidationError
from .models import Loja

class LojaForm(forms.ModelForm):
    class Meta:
        model = Loja
        fields = [
            'codempresa', 'razaosocial', 'nomefantasia', 'cnpj_loja', 
            'ie_loja', 'cep_loja', 'endereco_loja', 'bairro_loja', 
            'cidade_loja', 'estado'
        ]
        # Adiciona classes CSS opcionais ou estilização se necessário
        widgets = {
            'codempresa': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 01'}),
            'cnpj_loja': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '00.000.000/0000-00'}),
            'cep_loja': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '00000-000'}),
        }

    def clean_codempresa(self):
        """Valida se o código contém apenas números e respeita o tamanho da model."""
        codempresa = self.cleaned_data.get('codempresa', '').strip()
        
        if not codempresa.isdigit():
            raise ValidationError("O código da empresa deve conter apenas números.")
            
        return codempresa

    def clean_cnpj_loja(self):
        """Remove pontos/traços e valida o cálculo matemático dos dígitos do CNPJ."""
        cnpj = re.sub(r'\D', '', self.cleaned_data.get('cnpj_loja', ''))

        if len(cnpj) != 14:
            raise ValidationError("O CNPJ deve conter exatamente 14 números.")

        # Evita sequências repetidas inválidas comuns (Ex: 11111111111111)
        if cnpj == cnpj * 14:
            raise ValidationError("Este CNPJ é inválido.")

        # Validação do Primeiro Dígito Verificador
        pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma_1 = sum(int(cnpj[i]) * pesos_1[i] for i in range(12))
        digito_1 = 0 if soma_1 % 11 < 2 else 11 - (soma_1 % 11)

        # Validação do Segundo Dígito Verificador
        pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma_2 = sum(int(cnpj[i]) * pesos_2[i] for i in range(13))
        digito_2 = 0 if soma_2 % 11 < 2 else 11 - (soma_2 % 11)

        if int(cnpj[12]) != digito_1 or int(cnpj[13]) != digito_2:
            raise ValidationError("CNPJ inválido. Os dígitos verificadores não conferem.")

        # Retorna o CNPJ limpo com 14 dígitos numéricos para salvar no banco
        return cnpj

    def clean_cep_loja(self):
        """Remove hífens/pontos e valida se o CEP tem o tamanho correto antes de salvar."""
        cep = re.sub(r'\D', '', self.cleaned_data.get('cep_loja', ''))
        
        if len(cep) != 8:
            raise ValidationError("O CEP deve conter exatamente 8 dígitos numéricos.")
            
        return cep
