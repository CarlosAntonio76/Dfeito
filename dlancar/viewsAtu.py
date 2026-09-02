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
from .forms_atual import PedidoCompraForm, ItemPedidoFormSet

from dlancar.models import Defeito, Itensdefeito


from django.db import transaction
from django.contrib import messages
from django.db.models import Count


def listdefeito(request):
    if request.method == "GET":
        defeito = Defeito.objects.all()
        itens_defeito = Itensdefeito.objects.all()
        context = {
            'lista': defeito,
            'itens_defeito': itens_defeito,
        }
        return render(request, "lista.html", context)


def criar_pedido(request):
    template_name = 'order_form.html'
    if request.method == 'POST':
        form = PedidoCompraForm(request.POST)
        controle = Defeito()  # instância vazia
        formset = ItemPedidoFormSet(request.POST)
        if form.is_valid() and formset.is_valid():

            print("Form válido?", form.is_valid())
            print("Formset válido?", formset.is_valid())
            print("Erros form:", form.errors)
            print("Erros formset:", formset.errors)
            print('Erro novo eu criei', request.POST)


            product_ids = []
            has_error = False

            for f in formset:
                cd = f.cleaned_data or {}
                if cd.get('DELETE', False) or not f.has_changed():
                    continue

                product = cd.get('produto')
                print('Teste --> ', product)
                if not product:
                    f.add_error('product', 'Selecione um produto ou remova esta linha.')
                    has_error = True
                    continue

                if product.id in product_ids:
                    f.add_error('product', 'Produto já adicionado.')
                    has_error = True
                else:
                    product_ids.append(product.id)
                    print('Teste --> ', product)


            if has_error:
                # re-renderiza a página com erros nos formulários
                products = Produtos.objects.all()
                return render(request, template_name, {
                    'form': form,
                    'formset': formset,
                    'products': products,
                })

            # se passou por todas as validações, salva

            # teste salvar 
            with transaction.atomic():
                controle = form.save()
                print("Pedido salvo com id:", controle.id)

                formset.instance = controle
                saved_items = formset.save()
                print("Itens salvos:", saved_items)


            # fim teste salvar
            with transaction.atomic():
                controle = form.save()
                formset.instance = controle
                for f in formset:
                    if f.cleaned_data and not f.cleaned_data.get('DELETE', False):
                        qty = f.cleaned_data.get('qtde_defeito') or 0
                        price = f.cleaned_data.get('precoc') or 0
                        f.instance.subtotal = qty * price
                formset.save()

            return redirect('dlancar:listdefeito')

    else:
        form = PedidoCompraForm()
        controle = Defeito()
        formset = ItemPedidoFormSet(instance=controle)
    produto = Produtos.objects.all()

    return render(request, template_name, {
        'form': form,
        'formset': formset,
        'produto': produto,
    })
