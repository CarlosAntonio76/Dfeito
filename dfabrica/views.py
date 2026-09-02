from django.shortcuts import render, redirect
from .forms import FabricaForm
from dfabrica.models import Fabrica
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse



def lista_fabricas(request):
    template_name = 'lista_fabricas.html'
    fabricas = Fabrica.objects.all()
    return render(request, template_name, {"fabricas": fabricas})


def cadastrar_fabrica(request):
    template_name = 'cad_fabrica.html'
    if request.method == "POST":
        form = FabricaForm(request.POST)
        
        print("==== DEBUG GRAVAR FABRICA ====")
        print("Form válido?", form.is_valid())
        print("Erros form:", form.errors)

        if form.is_valid():
            form.save()
            messages.success(request, "Fábrica cadastrada com sucesso!")
            return redirect("dfabrica:listfabrica")
        else:
            messages.error(request, "Erro! Verifique os campos destacados.")
    else:
        form = FabricaForm()

    return render(request, template_name, {"form": form})



@csrf_exempt
def mensagem_cep_invalido(request):
    messages.error(request, "CEP inválido. Verifique e tente novamente.")
    return JsonResponse({"status": "ok"})


# Importação de fábricas
import pandas as pd

def importar_fabrica(request):
    template_name = 'sucesso.html'
        
    if request.method == 'POST' and 'arquivo' in request.FILES:
        arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
        df = pd.read_excel(arquivo_excel)
                

        for index, row in df.iterrows():
            # Mapeie as colunas do Excel para os campos do seu modelo
            Fabrica.objects.create(
                    id=row['id_fabrica'],
                    codfabrica=row['codfabrica'],
                    razaosocial=row['razaosocial'],
                    nomefantasia=row['nomefantasia'],
                    cnpj_fabrica=row['cnpj_fabrica'],
                    ie_fabrica=row['ie_fabrica'],
                    cep_fabrica=row['cep_fabrica'],
                    endereco_fabrica=row['endereco_fabrica'],
                    bairro_fabrica=row['bairro_fabrica'],
                    cidade_fabrica=row['cidade_fabrica'],
                    tel_fabrica=row['tel_fabrica'],
                    estado=row['estado']


                # ... outros campos
            )
        return render(request, template_name) # Ou redirecione
    return render(request, 'importarfabrica.html') # Sua view do formulário

