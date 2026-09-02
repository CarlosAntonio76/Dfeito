import pandas as pd
from django.db import transaction
from dproduto.models import Produtos
from dfabrica.models import Fabrica


def importar_produtos_excel(caminho_arquivo):
    # Lê o arquivo Excel
    df = pd.read_excel(caminho_arquivo)
    
    produtos_para_criar = []
    
    # Bloco atômico garante que ou tudo é salvo, ou nada é salvo em caso de erro
    with transaction.atomic():
        for index, row in df.iterrows():
            # Busca a categoria relacionada (ou cria se não existir, dependendo da sua regra de negócio)
            # Substitua 'nome_categoria' pelo nome da coluna no seu Excel
            fabrica, criado = Fabrica.objects.get_or_create(razaosocial=row['razaosocial'])
            
            # Cria a instância do Produto
            produto = Produtos(
                descricao=row['descricao'],
                precoc=row['precoc'],
                fabrica=fabrica # Atribuindo a ForeignKey
            )
            produtos_para_criar.append(produto)
            
        # Salva todos os objetos no banco de uma única vez (mais rápido)
        Produtos.objects.bulk_create(produtos_para_criar)