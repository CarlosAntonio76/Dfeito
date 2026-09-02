from django.shortcuts import render, redirect
from .forms import ItemPedidoFormSet
from .models import Produto, Pedido
from django.db import transaction

def criar_pedido(request):
    produtos = Produto.objects.all()
    if request.method == 'POST':
        formset = ItemPedidoFormSet(request.POST)
        if formset.is_valid():
            with transaction.atomic():
                pedido = Pedido.objects.create()
                total_geral = 0
                for form in formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        item_pedido = form.save(commit=False)
                        item_pedido.pedido = pedido
                        item_pedido.save()
                        total_geral += item_pedido.subtotal
                pedido.total_geral = total_geral
                pedido.save()
            return redirect('pedido_criado')
    else:
        formset = ItemPedidoFormSet(queryset=ItemPedido.objects.none())

    contexto = {
        'formset': formset,
        'produtos': produtos,
    }
    return render(request, 'compras/criar_pedido.html', contexto)

def pedido_criado(request):
    return render(request, 'compras/pedido_criado.html')
