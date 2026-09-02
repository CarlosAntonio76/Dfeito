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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Aplica automaticamente a estilização do Bootstrap em TODOS os campos
        for field_name, field in self.fields.items():
            # Mantém a classe se já existir, senão adiciona form-control
            existing_class = field.widget.attrs.get('class', '')
            if 'form-select' not in existing_class:
                field.widget.attrs['class'] = f'{existing_class} form-control'.strip()
                
    # novo 20/08 teste            
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            existing_class = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f'{existing_class} form-control'.strip()
        
        # SE FOR O CAMPO DE ESTADO (SELECT), APLICA A CLASSE DO BOOTSTRAP PARA SELECTS
        if 'estado' in self.fields:
            self.fields['estado'].widget.attrs['class'] = 'form-select'


    def clean_codempresa(self):
        """Garante que o código seja limpo e contenha apenas dígitos."""
        codempresa = self.cleaned_data.get('codempresa', '')
        
        # Converte para string e remove espaços ocultos
        codempresa_limpo = str(codempresa).strip()
        
        if not codempresa_limpo.isdigit():
            raise ValidationError("O código da empresa deve conter apenas números.")
            
        return codempresa_limpo

    def clean_cnpj_loja(self):
        # Remove qualquer caractere não numérico (pontos, traços, barras)
        cnpj = re.sub(r'\D', '', self.cleaned_data.get('cnpj_loja', ''))

        if len(cnpj) != 14:
            raise ValidationError("O CNPJ deve conter exatamente 14 números.")

        if cnpj == cnpj[0] * 14:
            raise ValidationError("CNPJ inválido (números repetidos).")

        # Algoritmo matemático dos dígitos verificadores
        pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma_1 = sum(int(cnpj[i]) * pesos_1[i] for i in range(12))
        digito_1 = 0 if soma_1 % 11 < 2 else 11 - (soma_1 % 11)

        pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma_2 = sum(int(cnpj[i]) * pesos_2[i] for i in range(13))
        digito_2 = 0 if soma_2 % 11 < 2 else 11 - (soma_2 % 11)

        if int(cnpj[12]) != digito_1 or int(cnpj[13]) != digito_2:
            raise ValidationError("CNPJ inválido. Os dígitos verificadores não conferem.")

        return cnpj

    def clean_cep_loja(self):
        cep = re.sub(r'\D', '', self.cleaned_data.get('cep_loja', ''))
        if len(cep) != 8:
            raise ValidationError("O CEP deve conter exatamente 8 números.")
        return cep
