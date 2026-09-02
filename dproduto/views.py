from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404
from dfabrica.models import Fabrica
from dmarca.models import Marca
from dcores.models import Cores
from dloja.models import Loja
from dlancar.models import PedidoItem
from dtamanhos.models import Tamanho
from dproduto.models import Produtos
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from dauth.models import User
import pandas as pd

from django.db.models import Sum, Count
from django.db.models.functions import Coalesce

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from django.core.paginator import Paginator


from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from django.db.models.functions import Coalesce

# <!-- #{% if produto.empresa.codempresa == empresa_atual.codempresa %} -->

def listproduto(request):

    template_name = 'list_produto2.html'
    
    ordenar = request.GET.get('ordenar', 'descricao')

    busca = request.GET.get('q', '').strip()
    
    filtro = request.GET.get('filtro', 'todos')
    
    # Novos para teste usuarios por empresa e produtos 
    # 1. Busca todas as empresas que este usuário tem permissão para acessar
    #minhas_empresas = request.user.perfil.empresas.all()
    
    #loja_id_sessao = request.session.get('loja_id') or request.session.get('empresa_id')
    #loja_atual = Loja.objects.filter(id=loja_id_sessao).first() or Loja.objects.first()
    
    #loja_atual = request.user.profile.empresas.all() # 24/07/2026
    
    # Novo em 27/07/2026
    user = request.user

    #if user.is_superuser:
    #    #loja_atual = request.user.profile.empresas.all() antigo
    #    loja_atual = None
    #else:
        #profile = user.profile antigo
        #loja_atual = profile.empresas.all() antigo
    #    profile = getattr(user, 'profile', None)
    #    loja_atual = profile.empresas.all() if profile else None

    # ==================================================
    # QUERY PRINCIPAL
    # ==================================================    
        
    produtos_qs = (
		Produtos.objects
		#.filter(usuario=request.user)
		.select_related(
			'empresa',
			'marca',
			'fabrica'
		)
		.annotate(

			qtd_defeitos=Coalesce(
				Sum('defeitos__quantidade'),
				0
			),

			ocorrencias=Coalesce(
				Count('defeitos'),
				0
			)

		)
		.only(
			'id',
			'codprod',
			'descricao',
			'referencia',
			'estoque',
			'reservado',
			'mostrar',
		
			'empresa__codempresa',
			'empresa__razaosocial',

			'marca__nome_marca',

			'fabrica__razaosocial'
		)
	)
     # 2. SE FOR USUÁRIO COMUM, TRAVA A BUSCA NAS EMPRESAS DO PERFIL DELE
    if not user.is_superuser:
        profile = getattr(user, 'profile', None)
        loja_atual = profile.empresas.all() if profile else None
        
        if loja_atual and loja_atual.exists():
            # Filtra apenas produtos que pertencem às lojas do lojista comum
            produtos_qs = produtos_qs.filter(empresa__in=loja_atual)
        else:
            # Se o lojista comum não tiver empresas selecionadas, não vê nada por segurança
            produtos_qs = Produtos.objects.none()
    else:
        # SE FOR SUPERUSUÁRIO (Carlos): Não aplica nenhuma trava de empresa (produtos_qs traz TUDO)
        loja_atual = None

    # Ordena os produtos pela descrição
    produtos_qs = produtos_qs.order_by('descricao')

    # ==================================================
    # BUSCA
    # ==================================================

    if busca:

        produtos_qs = produtos_qs.filter(

            Q(codprod__icontains=busca)

            |

            Q(descricao__icontains=busca)

            |

            Q(referencia__icontains=busca)

        )
        
    # 13/06/2026 teste filtro #
    # =====================================
	# FILTROS RÁPIDOS
	# =====================================

    if filtro == 'estoque':

        produtos_qs = produtos_qs.filter(
			estoque__gt=0
		)

    elif filtro == 'semestoque':

        produtos_qs = produtos_qs.filter(
			estoque__lte=0
		)

    elif filtro == 'defeito':

        produtos_qs = produtos_qs.filter(
			qtd_defeitos__gt=0
		)

    elif filtro == 'semdefeito':

        produtos_qs = produtos_qs.filter(
			qtd_defeitos=0
		)

    elif filtro == 'ranking':

        produtos_qs = produtos_qs.order_by(
			'-qtd_defeitos',
			'-ocorrencias'
		)
        
    elif filtro == 'situacao':
        produtos_qs = produtos_qs.filter(
			mostrar=False
		)
        
    # Ordenação padrão das colunas
    if filtro != 'ranking':
        if ordenar.startswith('-'):
            produtos_qs = produtos_qs.order_by(
				ordenar,
				'-codprod'
			)

        else:
            
            produtos_qs = produtos_qs.order_by(
				ordenar,
				'codprod'
			)
			
    # ==================================================
    # DASHBOARD
    # ==================================================

    total_produtos = Produtos.objects.count()

    total_estoque = (
        Produtos.objects.aggregate(
            total=Sum('estoque')
        )['total']
        or 0
    )

    total_defeitos = (
        PedidoItem.objects.aggregate(
            total=Sum('quantidade')
        )['total']
        or 0
    )

    total_ocorrencias = (
        PedidoItem.objects.count()
    )
    
    # ==============================================================================
    # CONFIGURAÇÃO DA PAGINAÇÃO BLINDADA PARA O TEMPLATE
    # ==============================================================================
    per_page = request.GET.get('per_page', 50)
    try:
        per_page = int(per_page)
    except ValueError:
        per_page = 50
       
    paginator = Paginator(produtos_qs, per_page)
    page = request.GET.get('page')
    
    # Captura os registros exatos da página atual
    produtos_paginados = paginator.get_page(page)
    
    
	# Contexto
  
    context = {

			'produtos': produtos_paginados, # novo era: 'produtos': produtos,
			'page_obj': produtos_paginados,
   			'produtos_qs': produtos_qs, # novo

			'empresa_atual': loja_atual,  
			'loja_atual': loja_atual, # novo teste 25/07/2026

			'busca': busca,

			'total_produtos': total_produtos,

			'total_estoque': total_estoque,

			'total_defeito': total_defeitos,

			'total_ocorrencias': total_ocorrencias,
			
			'per_page': per_page,
			
			'filtro': filtro,
			
			'ordenar': ordenar,

		}

    return render(
			request,
			template_name,
			context
		)


# Detalhe dos produtos 13/06/2026 
from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Count
from django.db.models.functions import Coalesce

from dproduto.models import Produtos


def detalhe_produto(request, pk):
    template_name = 'detalhe_produto.html'

    produto = (
        Produtos.objects
        .select_related(
            'empresa',
            'marca',
            'cor',
            'tamanho',
            'fabrica'
        )
        .get(pk=pk)
    )

    estatisticas = PedidoItem.objects.filter(
        produto=produto
    ).aggregate(

        estoque=Coalesce(
            Sum('quantidade'),
            0
        ),

        ocorrencias=Coalesce(
            Count('id'),
            0
        )

    )

    historico = (
        PedidoItem.objects
        .filter(produto=produto)
        .select_related(
            'pedido',
            'motivo'
        )
        .order_by('-id')
    )
    
    # 15/06/2026
    motivos = (
		PedidoItem.objects
		.filter(produto=produto)
		.values('motivo__motivo')
		.annotate(
			total=Sum('quantidade')
		)
		.order_by('-total')[:10]
	)
    
    ultimo_defeito = (
		PedidoItem.objects
		.filter(produto=produto)
		.select_related('pedido')
		.order_by('-pedido__data_lancamento')
		.first()
	)

    motivo_principal = motivos.first()
    
    total_defeitos = (
		PedidoItem.objects
		.filter(produto=produto)
		.aggregate(
			total=Sum('quantidade')
		)['total']
		or 0
	)

    context = {

        'produto': produto,

        'estoque': estatisticas['estoque'],

        'ocorrencias': estatisticas['ocorrencias'],

        'historico': historico,
        
        'total_defeitos': total_defeitos,

		'motivos': motivos,

		'ultimo_defeito': ultimo_defeito,

		'motivo_principal': motivo_principal,

		}

    return render(
        request,
        template_name,
        context
    )



# Fim detalhe dos produtos

@login_required(login_url='/auth/logar')
def listprodutos(request):
	template_name = 'list_produto2.html'
	produtos = Produtos.objects.select_related(
        'marca',
        'fabrica'
    ).annotate(

        estoque_total=Coalesce(
            Sum('pedidoitem__quantidade'),
            0
        ),

        defeito_total=Coalesce(
            Sum('pedidoitem__quantidade'),
            0
        )

    )[:6000]

	context = {

		'produtos': produtos,

		'total_produtos':
			produtos.count(),

		'total_estoque':
			sum(
				p.estoque_total
				for p in produtos
			),

		'total_defeito':
			sum(
				p.defeito_total
				for p in produtos
			)

	}

	return render(request, template_name, context)

# teste varios usuarios 19/06/2026
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Loja, Produtos

@login_required
def dashboard2(request):
    # 1. Busca todas as empresas que este usuário tem permissão para acessar
    minhas_empresas = request.user.perfil.empresas.all()
    
    # 2. Pega a empresa atual da sessão. Se não houver, pega a primeira da lista
    empresa_atual_id = request.session.get('empresa_ativa_id')
    
    empresa_ativa = None
    produtos = []
    
    if minhas_empresas.exists():
        if empresa_atual_id:
            empresa_ativa = minhas_empresas.filter(id=empresa_atual_id).first()
        
        # Fallback caso a sessão esteja vazia ou com ID inválido
        if not empresa_ativa:
            empresa_ativa = minhas_empresas.first()
            request.session['empresa_ativa_id'] = empresa_ativa.id
            
        # 3. Busca apenas os produtos que pertencem à empresa ativa selecionada
        produtos = Produto.objects.filter(empresa=empresa_ativa)

    context = {
        'minhas_empresas': minhas_empresas,
        'empresa_ativa': empresa_ativa,
        'produtos': produtos,
    }
    return render(request, 'dashboard.html', context)

@login_required
def alternar_empresa(request, empresa_id):
    # Garante que o usuário só mude para uma empresa à qual ele realmente pertença
    empresa = get_object_or_404(request.user.perfil.empresas, id=empresa_id)
    request.session['empresa_ativa_id'] = empresa.id
    return redirect('dashboard')

	
@login_required
def alternar_empresa(request, empresa_id):
    # Garante que o usuário só mude para uma empresa à qual ele realmente pertença
    empresa = get_object_or_404(request.user.perfil.empresas, id=empresa_id)
    request.session['empresa_ativa_id'] = empresa.id
    return redirect('dashboard2')



# Lista de produtos
#@login_required(login_url='/auth/logar')
#def listproduto(request):
#	template_name = 'list_produto.html'

	
#	prd = Produtos.objects.select_related('fabrica','marca').values('codprod', 'descricao',
#						  'precov', 'estoque', 'fabrica__codfabrica', 'fabrica__razaosocial', 'referencia',
#						  'precoc', 'fabrica__nomefantasia', 'marca__nome_marca').order_by('codprod')[1:28000]
#	prd = {'prd': prd}

#	return render(request, template_name, prd)

# SeuApp/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms_ import ProdutoForm


@login_required(login_url='/auth/logar')
def cadastro_produto(request):
	#template_names = "cad_produtos.html"
	#template_name = "cadastro_produto.html"

	template_name = "cadastroprd.html"
	empresa = Loja.objects.all()
	produto = Produtos.objects.all()
	unidade_choices = Produtos.CHOICE_UNIDADE
    
	#template_name = 'cad_produtos.html'
	if request.method == 'POST':
		form = ProdutoForm(request.POST)
		if form.is_valid():
			# Define o usuário logado automaticamente antes de salvar
			produto = form.save(commit=False)
			produto.usuario = request.user
			produto.mostrar = 'mostrar' in request.POST 
			produto.save()
			# Redireciona para outra página após o sucesso
			return redirect('listproduto') 
	else:
		# Se for um GET request, cria um formulário vazio
		form = ProdutoForm()
		
	return render(request, template_name, {'form': form, 'empresa': empresa,
										'produto': produto, 'unidade_choices': unidade_choices})


@csrf_exempt # Ignora a validação rígida de CSRF para este teste
def validar_produto(request):
    # Aceita tanto POST quanto requisições antigas em GET para testar
    codprod = request.POST.get('codprod') or request.GET.get('codprod')
    empresa_id = request.POST.get('empresa_id') or request.GET.get('empresa_id')
    
    # IMPORTANTE: Verifique se os nomes dos campos no banco são esses mesmos
    existe = Produtos.objects.filter(codprod=codprod, empresa_id=empresa_id).exists()
    
    return JsonResponse({'existe': existe})


# 17/06/2026
@csrf_exempt
def validar_descricao(request):
    if request.method == "POST":
        descricao = request.POST.get('descricao', '').strip()
        empresa_id = request.POST.get('empresa_id')
        
        # Filtra ignorando maiúsculas/minúsculas (iexact)
        existe = Produtos.objects.filter(descricao__iexact=descricao, empresa_id=empresa_id).exists()
        
        return JsonResponse({'existe': existe})
    
    return JsonResponse({'error': 'Método inválido'}, status=400)



# exportação produtos 
import pandas as pd

def importar_excel(request):
	if request.method == 'POST' and 'arquivo' in request.FILES:
		arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
		df = pd.read_excel(arquivo_excel)

		for index, row in df.iterrows():
			# 2. Lidar com o campo ForeignKey
			# Supondo que a coluna na planilha se chame 'nome_do_relacionado'
			# e que você tem um campo 'nome' único no ModeloRelacionado
			try:
				# Encontra a instância do objeto relacionado
				#objeto_relacionado1 = Loja.objects.get(id=row['empresa'])
				objeto_relacionado2 = Fabrica.objects.get(id=row['fabrica'])
				objeto_marca = Marca.objects.get(id=row['marca'])
				objeto_cor = Cores.objects.get(id=row['cor'])
				objeto_tamanho = Tamanho.objects.get(id=row['tamanho'])
				objeto_usuario = User.objects.get(id=row['usuario'])

			except Loja.DoesNotExist:
				print(f"Erro: Objeto relacionado '{row['empresa']}' não encontrado. Pulando linha.")
				print(f"Erro: Objeto relacionado '{row['fabrica']}' não encontrado. Pulando linha.")
				print(f"Erro: Objeto relacionado '{row['marca']}' não encontrado. Pulando linha.")
				continue

		for index, row in df.iterrows():
			# Mapeie as colunas do Excel para os campos do seu modelo
			Produtos.objects.create(
				#empresa=objeto_relacionado1,
				codprod=row['codprod'],
				descricao=row['descricao'],
				referencia=row['referencia'],
				data=row['data'],
				marca=objeto_marca,
				cor=objeto_cor,
				tamanho=objeto_tamanho,
				unidade=row['unidade'],
				fabrica=objeto_relacionado2,
				precoc=row['precoc'],
				precov=row['precov'],
				estoque=row['estoque'],
				reservado=row['reservado'],
				mostrar=row['mostrar'],
				usuario=objeto_usuario

				# ... outros campos
			)
		return render(request, 'sucesso.html') # Ou redirecione
	return render(request, 'importar.html') # Sua view do formulário

# site da importacao

#https://www.google.com/search?q=como+importar+dados+da+planilha+excel+para+modelo+django&sca_esv=7670df6d756a93b6&sxsrf=AE3TifNuQWxYiJP2k-nUpe1Aj-Ta7Wr09g%3A1767647566706&ei=Tilcafj2Kq_S1sQP5oC7oQ8&ved=0ahUKEwj41bSqqPWRAxUvqZUCHWbALvQQ4dUDCBE&uact=5&oq=como+importar+dados+da+planilha+excel+para+modelo+django&gs_lp=Egxnd3Mtd2l6LXNlcnAiOGNvbW8gaW1wb3J0YXIgZGFkb3MgZGEgcGxhbmlsaGEgZXhjZWwgcGFyYSBtb2RlbG8gZGphbmdvMgUQIRigATIFECEYoAEyBRAhGJ8FMgUQIRifBTIFECEYnwUyBRAhGJ8FMgUQIRifBTIFECEYnwUyBRAhGJ8FMgUQIRifBUjTSlCxDFicSXACeACQAQCYAc8BoAHqP6oBBjAuNTUuMbgBA8gBAPgBAZgCOqACl0KoAhTCAgcQIxgnGOoCwgIQEAAYAxi0AhjqAhiPAdgBAcICEBAuGAMYtAIY6gIYjwHYAQHCAgQQIxgnwgIKECMYgAQYJxiKBcICChAAGIAEGEMYigXCAg0QABiABBixAxhDGIoFwgIIEC4YgAQYsQPCAggQABiABBixA8ICCxAAGIAEGLEDGIoFwgIFEAAYgATCAgoQABiABBgUGIcCwgIOEAAYgAQYsQMYgwEYigXCAgYQABgWGB7CAggQABiABBiiBMICBRAAGO8FmAMG8QXS2YmbeiTxu7oGBggBEAEYCpIHBjIuNTQuMqAHg6UDsgcGMC41NC4yuAeMQsIHBzMuMTcuMzjIB8EBgAgA&sclient=gws-wiz-serp 
#https://www.google.com/search?q=como+enviar+o+arquivo+para+importacao+excel+para+model+usando+template+django&sca_esv=7670df6d756a93b6&sxsrf=AE3TifMzb2RiMOVGzHf5oG7GTPwoZ9fq-Q%3A1767649727619&ei=vzFcafnHJcnf1sQPvpKEoQo&ved=0ahUKEwi5o-iwsPWRAxXJr5UCHT4JIaQQ4dUDCBE&uact=5&oq=como+enviar+o+arquivo+para+importacao+excel+para+model+usando+template+django&gs_lp=Egxnd3Mtd2l6LXNlcnAiTWNvbW8gZW52aWFyIG8gYXJxdWl2byBwYXJhIGltcG9ydGFjYW8gZXhjZWwgcGFyYSBtb2RlbCB1c2FuZG8gdGVtcGxhdGUgZGphbmdvSKRxUOAHWPdvcAJ4AZABBJgB0wGgAb1zqgEHMC4xMDQuMbgBA8gBAPgBAZgCP6ACmkioAhTCAgoQABiwAxjWBBhHwgIEECMYJ8ICBRAAGO8FwgIIEAAYogQYiQXCAgcQIxgnGOoCwgIQEC4YAxi0AhjqAhiPAdgBAcICEBAAGAMYtAIY6gIYjwHYAQHCAg0QABiABBixAxhDGIoFwgIIEC4YgAQYsQPCAgsQABiABBixAxiDAcICBRAAGIAEwgIKEAAYgAQYQxiKBcICERAuGIAEGLEDGNEDGIMBGMcBwgIOEAAYgAQYsQMYgwEYigXCAhYQLhiABBixAxjRAxhDGIMBGMcBGIoFwgIQEAAYgAQYsQMYQxiDARiKBcICEBAuGIAEGEMYxwEYigUYrwHCAgsQLhiABBixAxiKBcICCxAuGIAEGLEDGIMBwgILEAAYgAQYsQMYigXCAggQABiABBixA8ICChAAGIAEGBQYhwLCAgYQABgWGB7CAggQABiABBiiBMICBRAhGKABwgIFECEYnwXCAgcQIRigARgKwgIEECEYCpgDBvEFRi16T2v9xy-IBgGQBgi6BgYIARABGAqSBwYyLjU5LjKgB--9BbIHBjAuNTkuMrgHkEjCBwcxLjM5LjIzyAenAYAIAA&sclient=gws-wiz-serp

#Bom
#https://www.google.com/search?q=como+importar+dados+da+planilha+excel+para+modelo+django+com+campo+forenkey&sca_esv=f1a6d5ece4c2b634&sxsrf=AE3TifM61IDk18urnBpqM9FlxMQukhfPyw%3A1767707440099&ei=MBNdaaXqBeyV5OUPzKC24Qk&ved=0ahUKEwilwqKwh_eRAxXsCrkGHUyQLZwQ4dUDCBE&uact=5&oq=como+importar+dados+da+planilha+excel+para+modelo+django+com+campo+forenkey&gs_lp=Egxnd3Mtd2l6LXNlcnAiS2NvbW8gaW1wb3J0YXIgZGFkb3MgZGEgcGxhbmlsaGEgZXhjZWwgcGFyYSBtb2RlbG8gZGphbmdvIGNvbSBjYW1wbyBmb3JlbmtleUjcKVD3FFjdKHABeACQAQCYAewBoAGODaoBBTAuOS4yuAEDyAEA-AEBmAIAoAIAmAMA4gMFEgExIECIBgGSBwCgB8kOsgcAuAcAwgcAyAcAgAgA&sclient=gws-wiz-serp

#

'''
@login_required(login_url='/auth/logar')
def cadproduto(request):
	template_name = 'cad_produtos.html'

	if request.method == "GET":
		template_name = 'cad_produtos.html'
		prd_list = Produtos.objects.all()
		prd_choices = Produtos.CHOICE_UNIDADE
		list_fab = Fabrica.objects.order_by('id')
		list_marc = Marca.objects.order_by('id')
		list_cor = Cores.objects.order_by('id')
		list_tam = Tamanho.objects.order_by('id')
		context = {'list_unidade': prd_choices, 'fab': list_fab, 'marc': list_marc, 'cr': list_cor, 'tam': list_tam}
		return render(request, template_name, context)
	elif request.method == "POST":
		codprod = request.POST.get('codprod')
		descricao = request.POST.get('descricao')
		referencia = request.POST.get('referencia')
		data = request.POST.get('data')
		unidade = request.POST.get('unidade')
		fabrica = request.POST.get('fabrica')
		marca = request.POST.get('marca')
		novoprecov = request.POST.get('precov').replace(',','.')
		novoprecoc = request.POST.get('precoc').replace(',','.')

		print('Preco Transformado:', novoprecoc)


		produto_existe = Produtos.objects.filter(codprod=codprod)

		if produto_existe.exists():
			messages.add_message(request, constants.WARNING, f"Produto, {codprod}, já existe")
			return redirect('/cadprod/cadproduto')


	try:

		pr = Produtos(
			codprod = codprod,
			descricao = descricao,
			data = data,
			unidade = unidade,
			referencia = referencia,
			fabrica_id = fabrica,
			marca_id = marca,
			precoc = novoprecoc,
			precov = novoprecov,
			usuario = request.user
			)

		pr.save()
		messages.add_message(request, constants.SUCCESS, f"Produto, {descricao}, cadastrado com sucesso.")
		return redirect('/cadprod/cadproduto')


	except Exception as e:
		messages.add_message(request, constants.ERROR, "Erro interno do sistema")
		print('Este é o erro', e)
		return redirect('/cadprod/cadproduto')


		
## novo

# exportação produtos 
import pandas as pd

def importar_excel(request):
	if request.method == 'POST' and 'arquivo' in request.FILES:
		arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
		df = pd.read_excel(arquivo_excel)

		for index, row in df.iterrows():
			# Mapeie as colunas do Excel para os campos do seu modelo
			Produtos.objects.create(
				#empresa=row['empresa'],
				codprod=row['codprod'],
				descricao=row['descricao'],
				data=row['data'],
				marca=row['marca'],
				cor=row['cor'],
				tamanho=row['tamanho'],
				unidade=row['unidade'],
				fabrica=row['fabrica'],
				precoc=row['precoc'],
				precov=row['precov'],
				estoque=row['estoque'],
				reservado=row['reservado'],
				mostrar=row['mostrar'],
				usuario=row['usuario'],

				# ... outros campos
			)
		return render(request, 'sucesso.html') # Ou redirecione
	return render(request, 'importar.html') # Sua view do formulário



'''


#import pandas as pd
from django.db import transaction
#from models import Produtos
#from dfabrica.models import Fabrica
from dloja.models import Loja
from dcores.models import Cores
from dtamanhos.models import Tamanho

'''
def importar_produtos_excel(request):
	if request.method == 'POST' and 'arquivo' in request.FILES:
		arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
		df = pd.read_excel(arquivo_excel)

    
		produtos_para_criar = []
    
		# Bloco atômico garante que ou tudo é salvo, ou nada é salvo em caso de erro
		with transaction.atomic():
			for index, row in df.iterrows():
				# Busca a categoria relacionada (ou cria se não existir, dependendo da sua regra de negócio)
				# Substitua 'nome_categoria' pelo nome da coluna no seu Excel
				fabrica, criado = Fabrica.objects.get_or_create(id=row['id_fabrica'])
				empresa, criado = Loja.objects.get_or_create(id=row['id_empresa'])
				cor, criado = Cores.objects.get_or_create(id=row['id_cor'])
				tamanho, criado = Tamanho.objects.get_or_create(id=row['id_tamanho'])
				usuario, criado = User.objects.get_or_create(id=row['id_usuario'])
				marca, criado = Marca.objects.get_or_create(id=row['id_marca'])

				
				# Cria a instância do Produto
				produto = Produtos(
					codempresa=row['codempresa'],
					empresa=empresa,
					codprod=row['codprod'],
					descricao=row['descricao'],
					referencia=row['referencia'],
					unidade=row['unidade'], # Verificar
					marca=marca,
					cor=cor,
					tamanho=tamanho,
					data=row['data'],
					estoque=row['estoque'],
					precoc=row['precoc'],
					precov=row['precov'],
					codfabrica=row['codfabrica'],
					fabrica=fabrica, # Atribuindo a ForeignKey
					reservado=row['reservado'],
					mostrar=row['mostrar'],
					usuario=usuario
				)
				
				print('Aguarde.... Importado produtos....')

				produtos_para_criar.append(produto)
				
			# Salva todos os objetos no banco de uma única vez (mais rápido)
			Produtos.objects.bulk_create(produtos_para_criar)
		
		return render(request, 'sucesso.html') # Ou redirecione
	
	return render(request, 'importar.html') # Sua view do formulário
'''

from datetime import datetime

		
# Importar 2 teste 03/06/2026
def importar_produtos_excel2(request):
	if request.method == 'POST' and 'arquivo' in request.FILES:
		arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input

		df = pd.read_excel(arquivo_excel)
   
    
		# Bloco atômico garante que ou tudo é salvo, ou nada é salvo em caso de erro
		with transaction.atomic():
			for index, row in df.iterrows():
				fabrica_obj, criado = Fabrica.objects.get_or_create(razaosocial=row['codfabrica'])
				marca_obj, criado = Marca.objects.get_or_create(id=row['id_marca'])	
				cor_obj, criado = Cores.objects.get_or_create(id=row['id_cor'])
				tamanho_obj, criado = Tamanho.objects.get_or_create(id=row['id_tamanho'])
				usuario_obj, criado = User.objects.get_or_create(id=row['id_usuario'])

				Produtos.objects.update_or_create(
					codempresa=row['codempresa'],
					codprod=row['codprod'],
					defaults={
						'descricao': row['descricao'],
						'codfabrica': row['codfabrica'],
						'fabrica': fabrica_obj,
						'estoque': row['estoque'],
						'referencia': row['referencia'],
						'unidade': row['unidade'],
						'marca': marca_obj,
						'cor':  cor_obj,
						'tamanho': tamanho_obj,
						'data': row['data'],
						'estoque': row['estoque'],
						'precoc': row['precoc'],
						'precov': row['precov'],
						'reservado': row['reservado'],
						'mostrar': row['mostrar'],
						'usuario': usuario_obj

					}

				)	
		return render(request, 'sucesso.html') # Ou redirecione
	
	return render(request, 'importar.html') # Sua view do formulário

		

'''
    # teste em 25/07/2026 paginacao este que funciona
    # ==================================================
    # PAGINAÇÃO
    # ==================================================
	#
 
    per_page = request.GET.get('per_page', 50)

    try:
       per_page = int(per_page)
    except ValueError:
       per_page = 50
       
   
    paginator = Paginator(
		produtos_qs,
		per_page
	)
	
      
    page = request.GET.get('page')
    

    produtos = paginator.get_page(page)
    
 '''
