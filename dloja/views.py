from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from dloja.models import Loja
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import re
import requests
from django.http import JsonResponse
from .models import EnderecoCEP




@login_required(login_url='/auth/logar')
def listloja(request):
	template_nameloja = 'loja_list.html'

	busca = request.GET.get('busca')

	if busca:
		produto_list = Loja.objects.filter(razaosocial__icontains=busca)
	else:
		produto_list = Loja.objects.all()

	paginator = Paginator(produto_list, 10)
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)

	return render(request, template_nameloja, {'page_obj': page_obj})


def mensagem(request):
	context = 'Pagina em construção, volte depois'
	return render(request, 'mensagem.html', {'context': context})


# 20/08/2026 - 17:07
@login_required(login_url='/auth/logar')
def cadloja(request):  # Certifique-se de que o nome da função bate com o seu urls.py
    template_name = 'cadloja.html'
    erro_cnpj = None
    erro_codigo = None
    dados_post = {}

    if request.method == 'POST':
        # 1. Captura tudo o que foi digitado na tela de forma limpa
        codempresa = request.POST.get('codempresa', '').strip()
        razaosocial = request.POST.get('razaosocial', '').strip()
        nomefantasia = request.POST.get('nomefantasia', '').strip()
        cnpj_loja = request.POST.get('cnpj_loja', '').strip()
        ie_loja = request.POST.get('ie_loja', '').strip()
        cep_loja = request.POST.get('cep_loja', '').strip()
        endereco_loja = request.POST.get('endereco_loja', '').strip()
        bairro_loja = request.POST.get('bairro_loja', '').strip()
        cidade_loja = request.POST.get('cidade_loja', '').strip()
        estado = request.POST.get('estado', 'MG')

        # Guarda os dados para não apagar o que o usuário digitou caso dê erro
        dados_post = {
            'codempresa': codempresa, 'razaosocial': razaosocial,
            'nomefantasia': nomefantasia, 'cnpj_loja': cnpj_loja,
            'ie_loja': ie_loja, 'cep_loja': cep_loja,
            'endereco_loja': endereco_loja, 'bairro_loja': bairro_loja,
            'cidade_loja': cidade_loja, 'estado': estado
        }

        # 2. VALIDAÇÃO DO CÓDIGO DA EMPRESA
        if not codempresa.isdigit():
            erro_codigo = "O código da empresa deve conter apenas números."

        # 3. VALIDAÇÃO DO CNPJ (Cálculo Matemático Rígido)
        cnpj_limpo = re.sub(r'\D', '', cnpj_loja)

        if len(cnpj_limpo) != 14:
            erro_cnpj = "O CNPJ deve conter exatamente 14 números."
        elif cnpj_limpo == cnpj_limpo[0] * 14:
            erro_cnpj = "CNPJ inválido (não pode ter todos os números iguais)."
        else:
            try:
                # Primeiro dígito verificador
                pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
                soma_1 = sum(int(cnpj_limpo[i]) * pesos_1[i] for i in range(12))
                digito_1 = 0 if soma_1 % 11 < 2 else 11 - (soma_1 % 11)

                # Segundo dígito verificador
                pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
                soma_2 = sum(int(cnpj_limpo[i]) * pesos_2[i] for i in range(13))
                digito_2 = 0 if soma_2 % 11 < 2 else 11 - (soma_2 % 11)

                if int(cnpj_limpo[12]) != digito_1 or int(cnpj_limpo[13]) != digito_2:
                    erro_cnpj = "CNPJ inválido. Os dígitos verificadores não conferem."
            except Exception:
                erro_cnpj = "Formato de CNPJ inválido."

        # 4. SALVAMENTO CRITICADO (Só salva se ambos os erros forem None)
        if not erro_cnpj and not erro_codigo:
            Loja.objects.create(
                codempresa=codempresa,
                razaosocial=razaosocial,
                nomefantasia=nomefantasia,
                cnpj_loja=cnpj_limpo,  # Salva limpo no banco de dados
                ie_loja=ie_loja,
                cep_loja=cep_loja,
                endereco_loja=endereco_loja,
                bairro_loja=bairro_loja,
                cidade_loja=cidade_loja,
                estado=estado
            )
            messages.success(request, "Empresa cadastrada com sucesso!")
            return redirect('listloja')  # Ajuste para a sua rota de listagem pós-sucesso
        else:
            # Envia uma mensagem global de aviso do Django
            messages.error(request, "Falha ao salvar. Corrija as inconsistências apontadas.")

    return render(request, template_name, {
        'erro_cnpj': erro_cnpj,
        'erro_codigo': erro_codigo,
        'dados': dados_post
    })


 # Alteração de lojas - 21/08/2026 - 15:55
@login_required(login_url='/auth/logar')
def altloja(request, id):
    template_name = 'cadloja.html'
    # Busca a loja existente pelo ID ou retorna erro 404 se não achar
    loja = get_object_or_404(Loja, id=id)
    
    erro_cnpj = None
    erro_codigo = None
    
    # Dicionário inicial populado com os dados atuais salvos no banco de dados
    dados_contexto = {
        'codempresa': loja.codempresa,
        'razaosocial': loja.razaosocial,
        'nomefantasia': loja.nomefantasia,
        'cnpj_loja': loja.cnpj_loja,
        'ie_loja': loja.ie_loja,
        'cep_loja': loja.cep_loja,
        'endereco_loja': loja.endereco_loja,
        'bairro_loja': loja.bairro_loja,
        'cidade_loja': loja.cidade_loja,
        'estado': loja.estado,
    }

    if request.method == 'POST':
        # Captura as novas informações digitadas pelo usuário na alteração
        codempresa = request.POST.get('codempresa', '').strip()
        razaosocial = request.POST.get('razaosocial', '').strip()
        nomefantasia = request.POST.get('nomefantasia', '').strip()
        cnpj_loja = request.POST.get('cnpj_loja', '').strip()
        ie_loja = request.POST.get('ie_loja', '').strip()
        cep_loja = request.POST.get('cep_loja', '').strip()
        endereco_loja = request.POST.get('endereco_loja', '').strip()
        bairro_loja = request.POST.get('bairro_loja', '').strip()
        cidade_loja = request.POST.get('cidade_loja', '').strip()
        estado = request.POST.get('estado', 'MG')

        # Sobrescreve o dicionário para manter o que foi digitado caso a validação falhe
        dados_contexto = {
            'codempresa': codempresa, 'razaosocial': razaosocial, 'nomefantasia': nomefantasia,
            'cnpj_loja': cnpj_loja, 'ie_loja': ie_loja, 'cep_loja': cep_loja,
            'endereco_loja': endereco_loja, 'bairro_loja': bairro_loja, 'cidade_loja': cidade_loja, 'estado': estado
        }

        # ----------------=======================================
        # VALIDAÇÕES DE DUPLICIDADE EXCLUINDO A PRÓPRIA LOJA
        # ----------------=======================================
        import re
        cnpj_limpo = re.sub(r'\D', '', cnpj_loja)

        if Loja.objects.filter(codempresa=codempresa).exclude(id=loja.id).exists():
            erro_codigo = "Este código de empresa já está sendo usado por outra loja."
        
        if Loja.objects.filter(cnpj_loja=cnpj_limpo).exclude(id=loja.id).exists():
            erro_cnpj = "Este CNPJ já está cadastrado em outra loja."

        # Se passou em todas as checagens, salva as alterações na loja atual
        if not erro_cnpj and not erro_codigo:
            loja.codempresa = codempresa
            loja.razaosocial = razaosocial
            loja.nomefantasia = nomefantasia
            loja.cnpj_loja = cnpj_limpo
            loja.ie_loja = ie_loja
            loja.cep_loja = cep_loja
            loja.endereco_loja = endereco_loja
            loja.bairro_loja = bairro_loja
            loja.cidade_loja = cidade_loja
            loja.estado = estado
            loja.save()
            
            messages.success(request, "Dados da loja alterados com sucesso!")
            return redirect('listloja') # Altere para o name correto da sua rota de listagem se necessário
        else:
            messages.error(request, "Erro ao salvar alterações. Verifique os campos.")
            
    # Procure pelo return render no final da função altloja e deixe assim:
    return render(request, template_name, {
        'erro_cnpj': erro_cnpj,
        'erro_codigo': erro_codigo,
        'dados': dados_contexto,
        'loja': loja,       # INCLUA ESTA LINHA EXPLICITAMENTE 🌟
        'editando': True
    })


@login_required(login_url='/auth/logar')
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


# 20/08/2026 17:52
def verificar_codigo_empresa(request):
    codigo = request.GET.get('codigo', '').strip()
    
    # Verifica se existe alguma loja cadastrada com este exato codempresa
    existe = Loja.objects.filter(codempresa=codigo).exists()
    
    return JsonResponse({
        'existe': existe,
        'mensagem': 'Este codigo de empresa ja esta cadastrado.' if existe else ''
    })


# 20/08/2026 - 16:15hs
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

# Novo para validar CNPJ na alteração
def verificar_cnpj_empresa(request):
    cnpj_digitado = request.GET.get('cnpj', '').strip()
    loja_id = request.GET.get('loja_id', '').strip() # Captura o ID vindo da tela
    
    cnpj_limpo = re.sub(r'\D', '', cnpj_digitado)
    
    # Inicia a consulta no banco de dados
    queryset = Loja.objects.filter(cnpj_loja=cnpj_limpo)
    
    # SE ESTIVER EDITANDO (loja_id preenchido), ignora o registro da própria loja
    if loja_id and loja_id.isdigit():
        queryset = queryset.exclude(id=int(loja_id))
        
    existe = queryset.exists()
    
    return JsonResponse({
        'existe': existe,
        'mensagem': 'Este CNPJ já está cadastrado em outra loja.' if existe else ''
    })

def verificar_cnpj_empresa(request):
    cnpj_digitado = request.GET.get('cnpj', '').strip()
    loja_id = request.GET.get('loja_id', '').strip() # Captura o ID vindo da tela
    
    cnpj_limpo = re.sub(r'\D', '', cnpj_digitado)
    
    # Inicia a consulta no banco de dados
    queryset = Loja.objects.filter(cnpj_loja=cnpj_limpo)
    
    # SE ESTIVER EDITANDO (loja_id preenchido), ignora o registro da própria loja
    if loja_id and loja_id.isdigit():
        queryset = queryset.exclude(id=int(loja_id))
        
    existe = queryset.exists()
    
    return JsonResponse({
        'existe': existe,
        'mensagem': 'Este CNPJ já está cadastrado em outra loja.' if existe else ''
    })




