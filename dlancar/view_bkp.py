import json
import logging

from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dcores.models import Cores
from dtamanhos.models import Tamanho
from dproduto.models import Produtos
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.http.response import HttpResponseRedirect

from django.urls import reverse
from django.views.generic import CreateView

from django.forms import inlineformset_factory
from dlancar.forms_ import DefeitoForm, ItensForm, OrderItens
from dlancar.models import Defeito, Itensdefeito


# Exemplo:
# https://felipefrizzo.github.io/post/form-inline/

def listdefeito(request):
    if request.method == "GET":
        defeito = Defeito.objects.all()
        context = {
            'lista': defeito,
        }
        return render(request, "lista.html", context)



def lancaritens(request):
    template_name = 'lancar.html'
    order_form = Defeito()

    form = DefeitoForm(request.POST or None, instance=order_form, prefix='main')
    formset = OrderItens(request.POST or None, instance=order_form, prefix='items')

    lista = [f.fields for f in formset][0]  # dict_keys
    *formset_fields, = lista  # transforma dict_keys em lista

    if 'id' in formset_fields:
        formset_fields.remove('id')

    if request.method == 'POST':
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            return redirect('listdefeito')

    providers = Fabrica.objects.all()
    context = {
        'form': form,
        'formset': formset,
        'providers': providers,
        'formset_fields': json.dumps(formset_fields)
    }
    return render(request, template_name, context)


def add_row_order_itens_hx(request):
    template_name = 'insereitens.html'
    form = ItensForm()
    context = {'order_item_form': form}
    return render(request, template_name, context)




def product_price(request):
    template_name = 'product_price_hx.html'
    url = request.get_full_path()
    print('url', url)
    print(url.split('-'))
    item = url.split('-')[0]
    print('item', item)
    product_pk = list(request.GET.values())[0]
    print('Produto', product_pk)
    product = Produtos.objects.get(pk=product_pk)
    print('Produto2', product)

    context = {'product': product, 'item': item[0]}
    return render(request, template_name, context)



def order_item_delete(request, pk):
    order_item = Itensdefeito.objects.get(pk=pk)
    order_item.delete()
    return HttpResponse('')