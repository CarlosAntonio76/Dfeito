from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404
from dtamanhos.models import Tamanho
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
import pandas as pd



# Listagem de Tamanhos
@login_required(login_url='auth/logar')
def listtam(request):
    template_name = 'list_tamanhos.html'
    
    # Captura o termo de busca enviado pelo formulário HTML
    busca = request.GET.get('busca', '')
    
    # Se houver busca, filtra os registros. Caso contrário, traz todos.
    if busca:
        # Busca ignorando maiúsculas/minúsculas no campo 'tamanho'
        tamanhos_list = Tamanho.objects.filter(tamanho__icontains=busca).order_by('id')
    else:
        tamanhos_list = Tamanho.objects.all().order_by('id')

    # Configura o Paginator para exibir exatamente 50 registros por página
    paginator = Paginator(tamanhos_list, 10)
    
    # Captura o número da página atual na URL (ex: ?page=2)
    page_number = request.GET.get('page')
    
    # Gera a lista correspondente à página atual
    lst = paginator.get_page(page_number)

    return render(request, template_name, {'lst': lst})


# Listagem de Tamanhos
#@login_required(login_url='auth/logar')
#def listtam(request):
#	template_name = 'list_tamanhos.html'

#	lst = Tamanho.objects.all()

#	return render(request, template_name, {'lst': lst})



# Cadastro de Tamanhos
@login_required(login_url='auth/logar')
def cadtam(request):
	template_name = 'cad_tamanhos.html'

	if request.method == "GET":
		tam_list = Tamanho.objects.all()
		return render(request, template_name, {'tam_list': tam_list})
	elif request.method == "POST":
		tamanho = request.POST.get('tamanho')

		verifica_tamanho = Tamanho.objects.filter(tamanho=tamanho)

		if verifica_tamanho.exists():
			messages.add_message(request, constants.WARNING, f"Tamanho, {tamanho}, já existe")
			return redirect('/cadtam/cadtam')

			
		if (len(tamanho.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo não pode ficar vazio')
			return redirect('/cadtam/cadtam')

		try:
			tm = Tamanho(
				tamanho = tamanho
				)

			tm.save()
			messages.add_message(request, constants.SUCCESS, f"Tamanho, {tamanho}, cadastrado com sucesso.")
			return redirect('/cadtam/cadtam')

		except Exception as e:
			messages.add_message(request, constants.ERROR, "Erro interno do sistema")
			print('Este é o erro', e)
			return redirect('/cadtam/cadtam')	



# Altera Tamanhos
@login_required(login_url='auth/logar')
def alttam(request, id):
	template_name = 'alt_tamanhos.html'
	alt_tam = get_object_or_404(Tamanho, id=id)

	if request.method == "POST":
		alt_tam.tamanho = request.POST.get('tamanho')

		existe_tamanho = Tamanho.objects.filter(tamanho=alt_tam.tamanho)


		if existe_tamanho.exists():
			messages.add_message(request, constants.WARNING, f'Tamanho "{alt_tam.tamanho}" já existe')
			return redirect('alttam', id=id)


		alt_tam.save()
		messages.add_message(request, constants.SUCCESS, f'Tamanho alterado com sucesso')
		return redirect('/cadtam/listtam')

	return render(request, template_name, {'alt_tam': alt_tam})



# Exclui Tamanhos
@login_required(login_url='/auth/logar')
def excluitamanho(request, id):
	template_name = 'conf_exclui_tamanhos.html'
	excluitamanho = Tamanho.objects.get(id=id)
		  
	if request.method == "POST":
		excluitamanho.delete()
		messages.add_message(request, constants.SUCCESS, f"Tamanho, {excluitamanho.tamanho}, excluido com sucesso!")
		return redirect('listtam')
	return render(request, template_name, {'excluitamanho': excluitamanho})



from django.db import transaction

def importar_tamanho(request):
	template_name = 'importar_tamanho.html'
	template_name_sucesso = 'sucessos.html'
	# exportar tamanho, teste 2
	if request.method == 'POST' and 'arquivo' in request.FILES:
			arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
			df = pd.read_excel(arquivo_excel)


			tamanhos_para_criar = []
		
			# Bloco atômico garante que ou tudo é salvo, ou nada é salvo em caso de erro
			with transaction.atomic():
				for index, row in df.iterrows():
					
					Tamanho.objects.create(
						tamanho=row['descricao'],
						reservado1=row['reservado']
					)
					
					
				# Salva todos os objetos no banco de uma única vez (mais rápido)
				Tamanho.objects.bulk_create(tamanhos_para_criar)
			
			return render(request, template_name_sucesso) # Ou redirecione
		
	return render(request, template_name) # Sua view do formulário