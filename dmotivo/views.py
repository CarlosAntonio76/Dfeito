from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from dloja.models import Loja
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render
from django.contrib.auth.decorators import login_required



# Lista de motivos de defeito
@login_required(login_url='/auth/logar')
def listmarca(request):
	template_name = 'list_motivod.html'

	md = MotivoDefeito.objects.all()
	md = {'md': md}

	return render(request, template_name, md)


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


