from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from dfabrica.models import Fabrica
from dcores.models import Cores
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
import pandas as pd



# Lista de cores
def listcores(request):
	template_name = 'list_cores.html'
 
	busca = request.GET.get('q', '').strip()
	


	cr = Cores.objects.all()
	cr = {'cr': cr, 'busca': busca}

	return render(request, template_name, cr)


# Cadastra cores
@login_required(login_url='/auth/logar')
def cadcores(request):
	template_name = 'cad_cores.html'

	if request.method =="GET":
		cores_list = Cores.objects.all()
		return render(request, template_name, {'cores_list': cores_list})
	elif request.method == "POST":
		nome_cor = request.POST.get('nome_cor')
		
		verifica_cor = Cores.objects.filter(nome_cor=nome_cor)

		if verifica_cor.exists():
			messages.add_message(request, constants.WARNING, f"Cor, {nome_cor}, já existe")
			return redirect('/cadcor/cadcores')

			
		if (len(nome_cor.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo não pode ficar vazio')
			return redirect('/cadcor/cadcores')

		try:
			cr = Cores(
				nome_cor = nome_cor
				)

			cr.save()
			messages.add_message(request, constants.SUCCESS, f"Cor, {nome_cor}, cadastrada com sucesso.")
			return redirect('/cadcor/cadcores')

		except Exception as e:
			messages.add_message(request, constants.ERROR, "Erro interno do sistema")
			print('Este é o erro', e)
			return redirect('/cadcor/cadcores')



# Altera cores
@login_required(login_url='/auth/logar')
def altcores(request, id):
	template_name ='altera_cores.html'
	altcor = get_object_or_404(Cores, id=id)


	if request.method == "POST":
		altcor.nome_cor = request.POST.get('nome_cor')

		existe_cor = Cores.objects.filter(nome_cor=altcor.nome_cor)

		if existe_cor.exists():
			messages.add_message(request, constants.WARNING, f'Existe cor cadastrada com este nome - "{altcor.nome_cor}"')
			return redirect('altcores', id=id)

		altcor.save()
		messages.add_message(request, constants.SUCCESS, f"Cor, {altcor.nome_cor}, alterada com sucesso.")
		return redirect('/cadcor/listcores')

	return render(request, template_name, {'altcor': altcor})



# Exclui Cores
@login_required(login_url='/auth/logar')
def excluicores(request, id):
	template_name = 'conf_exclui_cores.html'
	excluicor = Cores.objects.get(id=id)
		  
	if request.method == "POST":
			excluicor.delete()
			messages.add_message(request, constants.SUCCESS, f"Cor, {excluicor.nome_cor}, excluida com sucesso!")
			return redirect('listcores')
	return render(request, template_name, {'excluicor': excluicor})


# exportação cores 

def importar_cor(request):
	if request.method == 'POST' and 'arquivo' in request.FILES:
		arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
		df = pd.read_excel(arquivo_excel)

		for index, row in df.iterrows():

			# Mapeie as colunas do Excel para os campos do seu modelo
			Cores.objects.create(
				nome_cor=row['nome_cor'],
				reservado1=row['reservado1'],
				reservado2=row['reservado2']
			)
		return render(request, 'sucesso.html') # Ou redirecione
	return render(request, 'importar_cores.html') # Sua view do formulário
