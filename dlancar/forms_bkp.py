from django import forms

from dlancar.models import Defeito, Itensdefeito
from django.forms import inlineformset_factory


class DefeitoForm(forms.ModelForm):
    required_css_class = 'required'

    controle = forms.IntegerField(label='No Controle')

    class Meta:
        model = Defeito
        fields = '__all__'
        labels = {
            'empresa': 'Empresa',
            'data_lancamento': 'Data Lançamento'
             }
        
       

    def __init__(self, *args, **kwargs):
        super(DefeitoForm, self).__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            field.widget.attrs['data-field'] = field_name



class ItensForm(forms.ModelForm):
    required_css_class = 'required'

    id = forms.IntegerField(label='Código Produto')

    class Meta:
        model = Itensdefeito
        fields = ('controle', 'id', 'produto', 'qtde_defeito', 'precoc', 'mostrar', 'situacao',)
        labels = {
            "produto": "Código do Produto",
            "qtde_defeito": "Quantidade",
            "precoc": "Preço R$",
            "mostrar": "Visivel",
            "situaao": "Situação"
        }


    def __init__(self, *args, **kwargs):
        super(ItensForm, self).__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['data-field'] = field_name

        self.fields['controle'].label = ''
        self.fields['controle'].widget = forms.HiddenInput()
        self.fields['controle'].widget.attrs['data-field'] = 'controle'

        self.fields['id'].label = ''
        self.fields['id'].widget = forms.HiddenInput()
        self.fields['id'].widget.attrs['data-field'] = 'id'

        self.fields['precoc'].widget.attrs['step'] = 0.01


OrderItens = inlineformset_factory(
    Defeito,
    Itensdefeito,
    form=ItensForm,
    extra=0,
    can_delete=False,
    min_num=1,
    validate_min=True,
)