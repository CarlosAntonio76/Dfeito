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


def listdefeito(request):
    if request.method == "GET":
        defeito = Defeito.objects.all()
        context = {
            'lista': defeito,
        }
        return render(request, "lista.html", context)



from django.db import transaction
from django.contrib import messages
from django.db.models import Count

def criar_pedido(request):
    template_name = 'lancar.html'
    if request.method == 'POST':
        form = PedidoCompraForm(request.POST)
        formset = ItemPedidoFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            # Server-side: evitar produtos duplicados
            #product_ids = [f.cleaned_data.get('product').id for f in formset if not f.cleaned_data.get('DELETE', False)]
            
            # Novo correção
            #product_ids = [
            #f.cleaned_data.get('product').id
            #for f in formset
            #if f.cleaned_data.get('product') and not f.cleaned_data.get('DELETE', False)
            #]


            product_ids = []
            for f in formset:
                cd = f.cleaned_data or {}
                # ignora linhas marcadas para remoção ou sem dados
                if cd.get('DELETE', False) or not cd:
                    continue

                product = cd.get('product')
                if not product:
                    # adiciona erro na linha (será exibido junto ao form)
                    f.add_error('product', 'Selecione um produto ou remova esta linha.')
                    continue

                product_ids.append(product.id)
                print(product_ids)

            # se houver erros nas forms já sai para re-renderizar com erros visíveis
            if any(f.errors for f in formset):
                # renderiza o template normalmente (o template mostrará os erros)
                print('Estou aqui')
                messages.error(request, "Não é permitido repetir o mesmo produto. opa")
                return redirect('lancadefeito')
            elif len(product_ids) != len(set(product_ids)):
                messages.error(request, "Não é permitido repetir o mesmo produto.")
            else:
                with transaction.atomic():
                    order = form.save()
                    formset.instance = order
                    # recalcula subtotais antes de salvar (caso cliente não tenha)
                    for f in formset:
                        if not f.cleaned_data.get('DELETE', False):
                            qty = f.cleaned_data.get('qtde_defeito') or 0
                            price = f.cleaned_data.get('precoc') or 0
                            f.instance.subtotal = qty * price
                    formset.save()
                return redirect('dlancar:listdefeito')

            # Fim correção
       
    else:
        form = PedidoCompraForm()
        formset = ItemPedidoFormSet()
    products = Produtos.objects.all()

    return render(request, template_name, {
        'form': form,
        'formset': formset,
        'products': products,
    })
