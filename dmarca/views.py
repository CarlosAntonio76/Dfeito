from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404
from dmarca.models import Marca
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
import pandas as pd
from django.core.paginator import Paginator # Importação necessária

from django.db.models import Q # Importação necessária para busca complexa


@login_required(login_url='/auth/logar')
def listmarca(request):
    template_name = 'list_marca.html'
    
    # 1. Pega o termo digitado na barra de busca (se houver)
    search_query = request.GET.get('search', '')
    
    # 2. Busca inicial
    mr_list = Marca.objects.all().order_by('id')
    
    # 3. Se o usuário buscou algo, filtra por nome, reservado1 ou reservado2
    if search_query:
        mr_list = mr_list.filter(
            Q(nome_marca__icontains=search_query) |
            Q(reservado1__icontains=search_query) |
            Q(reservado2__icontains=search_query)
        )
    
    # 4. Configura o Paginator para exibir 50 itens por página
    paginator = Paginator(mr_list, 18)
    page_number = request.GET.get('page')
    mr = paginator.get_page(page_number)
    
    # Envia os dados e o termo pesquisado de volta para manter o texto na barra
    context = {
        'mr': mr,
        'search_query': search_query
    }
    return render(request, template_name, context)



# Lista de marcas
#@login_required(login_url='/auth/logar')
#def listmarca(request):
#	template_name = 'list_marca.html'
 

#	mr = Marca.objects.all()
#	mr = {'mr': mr}

#	return render(request, template_name, mr)


# Cadastra marcas
@login_required(login_url='/auth/logar')
def cadmarcas(request):
	template_name = 'cadastro_marcas.html'

	if request.method =="GET":
		marca_list = Marca.objects.all()
		return render(request, template_name, {'marca_list': marca_list})
	elif request.method == "POST":
		nome_marca = request.POST.get('nome_marca')
		
		verifica_marca = Marca.objects.filter(nome_marca=nome_marca)

		if verifica_marca.exists():
			messages.add_message(request, constants.WARNING, f"Marca, {nome_marca}, já existe")
			return redirect('/cadmarc/cadmarcas')

			
		if (len(nome_marca.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo não pode ficar vazio')
			return redirect('/cadmarc/cadmarcas')

		try:
			mc = Marca(
				nome_marca = nome_marca
				)

			mc.save()
			messages.add_message(request, constants.SUCCESS, f"Marca, {nome_marca}, cadastrada com sucesso.")
			return redirect('/cadmarc/cadmarcas')

		except Exception as e:
			messages.add_message(request, constants.ERROR, "Erro interno do sistema")
			print('Este é o erro', e)
			return redirect('/cadmarc/cadmarcas')


# Altera marca
@login_required(login_url='/auth/logar')
def altmarcas(request, id):
	template_name ='altera_marcas.html'
	altmarca = get_object_or_404(Marca, id=id)

	if request.method == "POST":
		altmarca.nome_marca = request.POST.get('nome_marca')
		
		altmarca.save()
		messages.add_message(request, constants.SUCCESS, f"Marca, {altmarca.nome_marca}, alterada com sucesso.")
		return redirect('/cadmarc/listmarca')

	return render(request, template_name, {'altmarca': altmarca})


# Exclui Marca
@login_required(login_url='/auth/logar')
def excluimarca(request, id):
	excluimc = Marca.objects.get(id=id)
		  
	if request.method == "POST":
			excluimc.delete()
			messages.add_message(request, constants.SUCCESS, 'Marca excluida com sucesso!')
			return redirect('listmarca')
	template_name = "conf_exclui_marca.html"
	excluimc = {"excluimc": excluimc}
	return render(request, template_name, excluimc)




# exportação marcas

def importar_marca(request):
	template_name = 'sucesso.html'
	if request.method == 'POST' and 'arquivo' in request.FILES:
		arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
		df = pd.read_excel(arquivo_excel)

		for index, row in df.iterrows():

			# Mapeie as colunas do Excel para os campos do seu modelo
			Marca.objects.create(
				nome_marca=row['nome_marca'],
				reservado1=row['reservado1'],
				reservado2=row['reservado2']
			)
		return render(request, template_name) # Ou redirecione
	return render(request, 'importar_marcas.html') # Sua view do formulário
