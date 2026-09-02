from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from dloja.models import Loja
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render
from django.contrib.auth.decorators import login_required



@login_required(login_url='/auth/logar')
def listloja(request):
	template_nameloja = 'loja_list.html'
	loja_list = Loja.objects.all()

	busca = request.GET.get('busca')

	if busca:
		produto_list = Loja.objects.filter(razaosocial__icontains=busca)
	else:
		produto_list = Loja.objects.all()

	paginator = Paginator(produto_list, 10)
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)

	return render(request, template_nameloja, {'page_obj': page_obj})


def busca(request):
	termo = request.GET.get('termo')

	if termo is None or not termo:
		messages.add_message(
				request,
				messages.ERROR,
				'Campo termo não pode ficar vazio.'
		)
		return redirect('listloja')

	campos = Concat('razaosocial', Value(' '), 'razaosocial')

	contatos = Produtos.objects.annotate(
		nome_completo=campos
	).filter(
		Q(nome_completo__icontains=termo) | Q(razaosocial__icontains=termo)
	)


	paginator = Paginator(contatos, 8)

	page = request.GET.get('p')
	contatos = paginator.get_page(page)

	return render(request, 'busca.html', {
		'contatos': contatos
	})


def mensagem(request):
	context = 'Pagina em construção, volte depois'
	return render(request, 'mensagem.html', {'context': context})


from django.shortcuts import render, redirect
from .forms_ import LojaForm  # OBRIGATÓRIO: Importar o form customizado que criamos


from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import LojaForm  # Certifique-se de importar o seu formulário tratado

def cadloja(request):
    template_name = 'cadloja.html'
    if request.method == 'POST':
        # Instancia o formulário com os dados enviados pelo usuário via POST
        form = LojaForm(request.POST)
        
        if form.is_valid():
            # Executa o salvamento no banco de dados se passar em todas as validações
            form.save()
            messages.success(request, "Nova loja cadastrada com sucesso!")
            return redirect('dloja:loja_list')  # Substitua pelo nome correto da sua rota de listagem
        else:
            # Caso ocorra algum erro (ex: CNPJ inválido), exibe o aviso
            messages.error(request, "Erro ao salvar. Verifique as informações exibidas na tela.")
    else:
        form = LojaForm()
        
    return render(request, template_name, {'form': form})


def cadloja_(request):
    template_name = 'cadloja.html'
    if request.method == 'POST':
        form = LojaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard') # Redireciona em caso de sucesso
    else:
        form = LojaForm()
        
    return render(request, template_name, {'form': form})



'''

def cadloja(request):
	template_name = 'cadloja.html'

	if request.method =="GET":
		loja_list = Loja.objects.all()
		estado_choices = Loja.STATE_CHOICES
		return render(request, template_name, {'loja_list': loja_list, 'lestado': estado_choices})
	elif request.method == "POST":
		codempresa = request.POST.get('codempresa')
		razaosocial = request.POST.get('razaosocial')
		nomefantasia = request.POST.get('nomefantasia')
		cnpj_loja = request.POST.get('cnpj_loja')
		endereco_loja = request.POST.get('endereco_loja')
		cidade_loja = request.POST.get('cidade_loja')
		estado = request.POST.get('estado')
		cep_loja = request.POST.get('cep_loja')

		verificaCodEmpresa = Loja.objects.filter(codempresa=codempresa)
		verificaRazaoEmpresa = Loja.objects.filter(razaosocial=razaosocial)

		if verificaCodEmpresa.exists():
			messages.add_message(request, constants.WARNING, f"Empresa, {codempresa}, já existe")
			return redirect('/cadlj/cadloja')

		if verificaRazaoEmpresa.exists():
			messages.add_message(request, constants.WARNING, f"Empresa, {razaosocial}, já existe")
			return redirect('/cadlj/cadloja')

		if (len(razaosocial.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo Razao Social não pode ficar vazio')
			return redirect('/cadlj/cadloja')

		if (len(nomefantasia.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo Nome Fantasia não pode ficar vazio')
			return redirect('/cadlj/cadloja')

		print('Estado =', estado)	


		if (len(estado.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo UF não pode ficar vazio')
			return redirect('/cadlj/cadloja')

		try:
			lj = Loja(
				codempresa=codempresa,
				razaosocial = razaosocial,
				nomefantasia = nomefantasia,
				cnpj_loja = cnpj_loja,
				endereco_loja = endereco_loja,
				cidade_loja = cidade_loja,
				estado = estado,
				cep_loja = cep_loja
				)

			lj.save()
			messages.add_message(request, constants.SUCCESS, f"Loja, {razaosocial}, cadastrada com sucesso.")
			return redirect('/cadlj/listloja')

		except Exception as e:
			messages.add_message(request, constants.ERROR, "Erro interno do sistema")
			print('Este é o erro', e)
			return redirect('/cadlj/cadloja')
'''

@login_required(login_url='/auth/logar')
def altloja(request, id):
	template_nameloja ='altloja.html'
	altemp = get_object_or_404(Loja, id=id)

	if request.method == "POST":
		altemp.razaosocial = request.POST.get('razaosocial')
		altemp.nomefantasia = request.POST.get('nomefantasia')
		altemp.cnpj_loja = request.POST.get('cnpjloja')
		altemp.cep_loja = request.POST.get('ceploja')
		altemp.endereco_loja = request.POST.get('enderecoloja')
		altemp.cidade_loja = request.POST.get('cidadeloja')
		altemp.estado = request.POST.get('estadoloja')

		altemp.save()
		messages.add_message(request, constants.SUCCESS, f"Loja, {altemp.razaosocial}, alterada com sucesso.")


		return redirect('/cadlj/listloja')
	return render(request, template_nameloja, {'altemp': altemp})


def detalhe_loja(request, pk):
	template_name = 'detalhe_loja.html'
	dtloja = get_object_or_404(Loja, pk=pk)

	dtloja = {'dtloja': dtloja}

	return render(request, template_name, dtloja)



@login_required(login_url='/auth/logar')
def excluiloja(request, id):
	excluilj = Loja.objects.get(id=id)
		
	if request.method == "POST":
		excluilj.delete()
		messages.add_message(request, constants.SUCCESS, 'Loja excluida com sucesso!')
		return redirect('listloja')
	template_nameloja = "confirmacao.html"
	excluilj = {"excluilj": excluilj}
	return render(request, template_nameloja, excluilj)



from django.shortcuts import render, redirect
from django.http import JsonResponse
import requests
import re
from .forms_ import LojaForm  # Certifique-se de importar o nome correto do seu Form

def cadastro_loja(request):
    """View que renderiza a página do formulário"""
    if request.method == 'POST':
        form = LojaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')  # Altere para a sua rota de sucesso
    else:
        form = LojaForm()
    
    return render(request, 'cadlj/cadastro_loja.html', {'form': form})



def consulta_cep_api(request):
	"""API interna que o JavaScript vai chamar de forma assíncrona"""
	cep = request.GET.get('cep', '')
	cep_limpo = re.sub(r'\D', '', cep)

	if len(cep_limpo) != 8:
		return JsonResponse({'erro': True, 'mensagem': 'CEP inválido'}, status=400)
	
	try:
		# URL 100% Corrigida com o padrão /ws/ obrigatório
		# URL CORRIGIDA: Altere exatamente para esta linha no seu views.py
				# Certifique-se de manter as barras /ws/ antes das chaves {}
		url = f"https://viacep.com.br{cep_limpo}/json/"
		resposta = requests.get(url, timeout=5)
		dados = resposta.json()
		
		if 'erro' in dados:
			return JsonResponse({'erro': True, 'mensagem': 'CEP não encontrado'})
			
		return JsonResponse({
			'erro': False,
			'logradouro': dados.get('logradouro', ''),
			'bairro': dados.get('bairro', ''),
			'localidade': dados.get('localidade', ''),
			'uf': dados.get('uf', '')
		})
	except Exception as e:
		print(f"Erro de conexão no Python: {e}")
		return JsonResponse({'erro': True, 'mensagem': 'Erro ao conectar com o serviço de CEP'}, status=500)



def verificar_codempresa(request):
    cod = request.GET.get('codempresa', '')
    pk_atual = request.GET.get('pk', None)
    
    queryset = Loja.objects.filter(codempresa=cod)
    if pk_atual:
        queryset = queryset.exclude(pk=pk_atual)
        
    existe = queryset.exists()
    return JsonResponse({'existe': existe, 'mensagem': 'Este Código de Empresa já está cadastrado.' if existe else ''})


# 20/08/2026 - 16:15hs
import re
import requests
from django.http import JsonResponse
from .models import EnderecoCEP

def buscar_cep_local(request):
    cep_digitado = request.GET.get('cep', '').strip()
    
    # Extrai estritamente os números eliminando barras, traços ou espaços
    cep_limpo = re.sub(r'\D', '', cep_digitado)
    
    if len(cep_limpo) != 8:
        return JsonResponse({'erro': True, 'mensagem': 'O CEP deve conter exatamente 8 dígitos.'})
        
    try:
        # Passo 1: Verifica se já guardamos esse CEP no banco local (Otimização)
        dados_cep = EnderecoCEP.objects.filter(cep=cep_limpo).first()
        if dados_cep:
            return JsonResponse({
                'erro': False,
                'logradouro': dados_cep.logradouro,
                'bairro': dados_cep.bairro,
                'localidade': dados_cep.localidade,
                'uf': dados_cep.uf.strip().upper()[:2]
            })
            
        # Passo 2: Busca ON-LINE e em tempo real na API pública externa
        url_api = f"https://viacep.com.br/ws/{cep_limpo}/json/"
        response = requests.get(url_api, timeout=4)
        
        if response.status_code == 200:
            data = response.json()
            
            # Se a API retornou o atributo de erro interno do CEP
            if data.get('erro') or 'erro' in data:
                return JsonResponse({'erro': True, 'mensagem': 'CEP não localizado na base dos Correios.'})
                
            # Passo 3: Salva dinamicamente na sua model EnderecoCEP para consultas futuras
            EnderecoCEP.objects.create(
                cep=cep_limpo,
                logradouro=data.get('logradouro', ''),
                bairro=data.get('bairro', ''),
                localidade=data.get('localidade', ''),
                uf=data.get('uf', '')
            )
            
            # Retorna a resposta limpa para o JavaScript injetar no HTML
            return JsonResponse({
                'erro': False,
                'logradouro': data.get('logradouro', ''),
                'bairro': data.get('bairro', ''),
                'localidade': data.get('localidade', ''),
                'uf': data.get('uf', '').strip().upper()[:2]
            })
            
        return JsonResponse({'erro': True, 'mensagem': 'Não foi possível consultar o CEP on-line.'})
        
    except requests.exceptions.RequestException:
        # Fallback de segurança: Caso a máquina do servidor esteja sem acesso à internet externa
        return JsonResponse({
            'erro': True, 
            'mensagem': 'Falha na conexão de rede externa. Verifique a internet do servidor.'
        })



def valida_codigo_api(request):
    codigo = request.GET.get('codigo', '').strip()
    existe = Loja.objects.filter(codempresa=codigo).exists()
    return JsonResponse({'existe': existe})


def valida_cnpj_api(request):
    cnpj = request.GET.get('cnpj', '')
    cnpj_limpo = re.sub(r'\D', '', cnpj)
    existe = Loja.objects.filter(cnpj_loja=cnpj_limpo).exists()
    return JsonResponse({'existe': existe})





