import re
from django import forms
from .models import Loja

class LojaForm(forms.ModelForm):
    # O Django gerará automaticamente os campos com as classes CSS corretas
    cnpj_loja = forms.CharField(label="CNPJ loja", widget=forms.TextInput(attrs={'class': 'form-control'}))
    cep_loja = forms.CharField(label="CEP loja", widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Loja
        fields = '__all__'
        widgets = {
            'codempresa': forms.TextInput(attrs={'class': 'form-control'}),
            'razaosocial': forms.TextInput(attrs={'class': 'form-control'}),
            'nomefantasia': forms.TextInput(attrs={'class': 'form-control'}),
            'ie_loja': forms.TextInput(attrs={'class': 'form-control'}),
            'endereco_loja': forms.TextInput(attrs={'class': 'form-control'}),
            'bairro_loja': forms.TextInput(attrs={'class': 'form-control'}),
            'cidade_loja': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.TextInput(attrs={'class': 'form-control'}),
        }

    # 1. Validação do Código da Empresa (Funcionando perfeitamente no seu print)
    def clean_codempresa(self):
        codempresa = self.cleaned_data.get('codempresa')
        if Loja.objects.filter(codempresa=codempresa).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Este Código de Empresa já está cadastrado.")
        return codempresa

    # 2. Validação Matemática Real de CNPJ no Backend
    def clean_cnpj_loja(self):
        cnpj = self.cleaned_data.get('cnpj_loja')
        cnpj_limpo = re.sub(r'\D', '', cnpj)

        if len(cnpj_limpo) != 14:
            raise forms.ValidationError("O CNPJ deve conter exatamente 14 números.")
            
        if cnpj_limpo in [c * 14 for c in "0123456789"]:
            raise forms.ValidationError("CNPJ inválido.")

        # Multiplicadores nativos sem vírgulas perdidas
        soma_1 = 0
        multiplicadores_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        for i in range(12):
            soma_1 += int(cnpj_limpo[i]) * multiplicadores_1[i]
        digito_1 = 0 if soma_1 % 11 < 2 else 11 - (soma_1 % 11)

        soma_2 = 0
        multiplicadores_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        for i in range(13):
            soma_2 += int(cnpj_limpo[i]) * multiplicadores_2[i]
        digito_2 = 0 if soma_2 % 11 < 2 else 11 - (soma_2 % 11)

        if int(cnpj_limpo[12]) != digito_1 or int(cnpj_limpo[13]) != digito_2:
            raise forms.ValidationError("CNPJ inválido (dígitos verificadores incorretos).")

        return cnpj_limpo

    # 3. Validação de CEP no Backend
    def clean_cep_loja(self):
        cep = self.cleaned_data.get('cep_loja')
        cep_limpo = re.sub(r'\D', '', cep)
        if len(cep_limpo) != 8:
            raise forms.ValidationError("O CEP deve conter exatamente 8 números.")
        return cep_limpo
