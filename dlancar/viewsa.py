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
#from .forms import PedidoCompraForm, ItemPedidoFormSet

#from dlancar.models import Defeito, Itensdefeito

from dlancar.models import Defeito, PedidoItem
from dauth.models import User



def listdefeito(request):
    if request.method == "GET":
        defeito = Defeito.objects.all()
        itens_defeito = PedidoItem.objects.all()
        context = {
            'defeito': defeito, 'itens': itens_defeito
        }
        return render(request, "lista.html", context)


from django.db import transaction
from django.contrib import messages
from django.db.models import Count
from django.http import JsonResponse


from .models import Defeito
from .forms_atual import PedidoForm, PedidoItemFormSet
from decimal import Decimal


def criar_pedido(request):
    if request.method == "POST":
        form = PedidoForm(request.POST)
        formset = PedidoItemFormSet(request.POST, prefix="itens")
        if form.is_valid() and formset.is_valid():

            pedido = form.save()
            itens = formset.save(commit=False)
          
            for item in itens:
                item.pedido = pedido
                item.preco = Decimal(str(item.produto.precoc).replace(",", "."))
                #item.preco = item.produto.precoc
                item.save()
            return redirect("dlancar:pedido_detalhe", pk=pedido.pk)
    else:
        form = PedidoForm()
        formset = PedidoItemFormSet(prefix="itens")

    produtos = Produtos.objects.all()
    return render(request, "criar_pedido.html", {
        "form": form,
        "formset": formset,
        "produtos": produtos,
    })


def pedido_detalhe(request, pk):
    pedido = get_object_or_404(Defeito, pk=pk)
    total = sum(item.subtotal for item in pedido.itens.all())  # agora sem sum(item.subtotal() ()
    return render(request, "pedido_detalhe.html", {"pedido": pedido, "total": total})
