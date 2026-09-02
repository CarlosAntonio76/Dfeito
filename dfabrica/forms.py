from django import forms
from dfabrica.models import Fabrica
import re

class FabricaForm(forms.ModelForm):

    class Meta:
        model = Fabrica
        fields = [
            'razaosocial', 'nomefantasia', 'cnpj_fabrica',
            'cep_fabrica', 'endereco_fabrica', 'bairro_fabrica',
            'cidade_fabrica', 'estado', 'ie_fabrica', 'tel_fabrica'
        ]
        widgets = {
            'razaosocial': forms.TextInput(attrs={'class': 'form-control'}),
            'nomefantasia': forms.TextInput(attrs={'class': 'form-control'}),
            'cnpj_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'ie_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'cep_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'endereco_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'bairro_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'cidade_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'tel_fabrica': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }

    # Validação oficial de CNPJ
    def clean_cnpj_fabrica(self):
        cnpj = self.cleaned_data.get("cnpj_fabrica", "")
        cnpj_num = re.sub(r"\D", "", cnpj)

        if len(cnpj_num) != 14:
            raise forms.ValidationError("CNPJ inválido.")

        if cnpj_num == cnpj_num[0] * 14:
            raise forms.ValidationError("CNPJ inválido.")

        pesos1 = [5,4,3,2,9,8,7,6,5,4,3,2]
        pesos2 = [6] + pesos1

        soma = sum(int(cnpj_num[i]) * pesos1[i] for i in range(12))
        dig1 = 11 - (soma % 11)
        dig1 = 0 if dig1 >= 10 else dig1

        soma = sum(int(cnpj_num[i]) * pesos2[i] for i in range(13))
        dig2 = 11 - (soma % 11)
        dig2 = 0 if dig2 >= 10 else dig2

        if not (str(dig1) == cnpj_num[12] and str(dig2) == cnpj_num[13]):
            raise forms.ValidationError("CNPJ inválido.")

        return f"{cnpj_num[:2]}.{cnpj_num[2:5]}.{cnpj_num[5:8]}/{cnpj_num[8:12]}-{cnpj_num[12:]}"
