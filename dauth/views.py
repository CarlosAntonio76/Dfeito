from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from . utils import password_is_valid, email_html
from django.contrib.auth.models import User
from django.contrib.messages import constants
from django.contrib import messages
from django.contrib import auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from .models import Profile
import logging
from dloja.models import Loja



@login_required(login_url='/auth/logar')
def listusuarios(request):
	template_nameusuarios = 'list_usuarios.html'
	list_usuarios = User.objects.all()
	return render(request, template_nameusuarios, {'list_usuarios': list_usuarios})

@login_required(login_url='/auth/logar')
def alterausuario(request, id):
	template_name = 'altera_usuario.html'
	usu = User.get_object_or_404(User, id=id)
	instance = {'usu': usu}

	print('Usuario:' ,usu)
	return render(request, template_name, usu)




def cadusuario(request):
    template_name = 'cadusuarios.html'  # Altere para o caminho exato do seu HTML se necessário

    if request.method == "GET":
        # 1. Busca todas as lojas cadastradas no banco de dados
        lojas_db = Loja.objects.all()
        
        # 2. Passa a lista de lojas para renderizar no template HTML
        return render(request, template_name, {'lojas': lojas_db})
    
    elif request.method == "POST":
		# 3. Captura os dados textuais enviados pelo formulário
        nomeusuario = request.POST.get('nomeusuario')
        email = request.POST.get('email')
        senhausuario = request.POST.get('senhausuario')
        confirmar_senha = request.POST.get('confirmar_senha')

		# 4. Captura a LISTA de IDs das lojas selecionadas (ex: ['2', '3'])
        ids_lojas_selecionadas = request.POST.getlist('lojas')

	# 5. Validação simples de senha
    # 
 	
    if senhausuario != confirmar_senha:
        messages.add_message(request, constants.ERROR, 'As senhas não conferem')
        return redirect('cadusuario')

	# 6. Validação: Garante que o usuário selecionou ao menos uma loja
    if not ids_lojas_selecionadas:
        messages.add_message(request, constants.ERROR, 'Selecione ao menos uma loja para o usuário.')
        return redirect('cadusuario')

    try:
		# 7. Busca todas as instâncias das lojas selecionadas usando o operador '__in'
        lojas_instancias = Loja.objects.filter(id__in=ids_lojas_selecionadas)
		
        if not lojas_instancias.exists():
            messages.add_message(request, constants.ERROR, "Nenhuma loja válida foi encontrada.")
            return redirect('cadusuario')

		# =========================================================================
		# SALVAMENTO EXATO COM BASE NA SUA MODEL
		# =========================================================================
   
        from django.contrib.auth.models import User
		
		# 1. Cria o usuário padrão do Django (isso dispara automaticamente o create_profile)
        novo_usuario = User.objects.create_user(
			username=nomeusuario, 
			email=email, 
			password=senhausuario
		)
		
		# 2. Como o receiver já criou o profile, acessamos ele via 'profile' (seu related_name)
		# e salvamos a lista de lojas no campo ManyToMany chamado 'empresas'
        novo_usuario.profile.empresas.set(lojas_instancias)
		
		# =========================================================================
		
		# Mensagem de sucesso após salvar de verdade no banco de dados
        messages.add_message(request, constants.SUCCESS, f"Usuário {nomeusuario} cadastrado com sucesso.")
        return redirect('logar')

    except Exception as e:
		# Trata erros inesperados e exibe o log técnico no terminal
        messages.add_message(request, constants.ERROR, "Erro interno ao cadastrar usuário")
        print('--- ERRO DETALHADO NO CADASTRO DE USUÁRIO ---')
        print(e)
        print('---------------------------------------------')
        return redirect('cadusuario')





'''
def cadusuario(request):
	template_name = 'cadusuarios.html'

	if request.method =="GET":
		#if request.user.is_authenticated:
		#	return redirect('/') 
		return render(request, template_name)
	elif request.method == "POST":
		username = request.POST.get('nomeusuario')
		email = request.POST.get('email')
		senha = request.POST.get('senhausuario')
		confirmar_senha = request.POST.get('confirmar_senha')

		if User.objects.filter(username=username):
			messages.add_message(request, constants.WARNING, f"Usuário {username}, já existe")
			return redirect('/auth/cadusuario')

		existeemail = User.objects.filter(email=email)

		if existeemail:
			messages.add_message(request, constants.WARNING, f"Este email {email} já existe")
			return redirect('/auth/cadusuario')

		if not password_is_valid(request, senha, confirmar_senha):
			print('Conferindo as senhas: ', senha, confirmar_senha)
			return redirect('/auth/cadusuario')

		try:
			user = User.objects.create_user(username=username,
											email=email,
											password=senha,
											is_active=False)

			user.save()
			messages.add_message(request, constants.SUCCESS, "Usuário cadastrado com sucesso!")
			return redirect('/auth/logar')

		except Exception as e:
			messages.add_message(request, constants.ERROR, "Erro interno do sistema")
			print('Este é o erro', e)
			return redirect('/auth/cadusuario')

'''



# ----------------------- Login --------------------------- #
def logar(request):
	if request.method =="GET":
		if request.user.is_authenticated:
			return redirect('/')
		return render(request, 'login.html')
	elif request.method =="POST":
		username = request.POST.get('nomeusuario')
		senha = request.POST.get('senhausuario')

		logger = logging.getLogger(__name__)
		user = authenticate(request, username=username, password=senha)
		p = Profile.objects.all()

		for profile in p:
			if user is not None:
				profile.nfalhas = 0
				profile.save()
				logger.info("Loggin efetuado com sucesso!")
				auth.login(request, user)
				return redirect('/dashboard') 
			else:
				profile.nfalhas += 1
				profile.save()
				print('Teste II', profile.nfalhas)

				if profile.nfalhas >= 3:
					messages.error(request, "Você excedeu o número de tentativas. Um e-mail foi enviado para redefinir sua senha.")
					logger.error(f"Excedeu número de tentativas {profile.nfalhas}")
					profile.nfalhas = 0
					profile.save()
					auth.logout(request)
					return redirect('/auth/cadusuario') # Testando, aqui funcao para redefinir senha
					# Enviar email de redefinição aqui
				else:
					logger.error(f"Loggin falhou na tentativa {profile.nfalhas}")
					messages.error(request, f"Usuário ou senha invalidos. Tentativa(s) restante(s): {3 - profile.nfalhas}")
			return render(request, 'login.html', {'user': user})


#def sair(request):
#    messages.add_message(request, constants.SUCCESS, 'Programa fechado com sucesso')
#    auth.logout(request)
#    return redirect('/auth/logar')


def sair(request):
    auth.logout(request)
    return redirect('/auth/logar')  # Mude para o nome da sua URL de login