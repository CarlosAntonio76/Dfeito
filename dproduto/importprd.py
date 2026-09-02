import pandas as pd
from django.shortcuts import render
from .models import Produtos

def importar_excel(request):
    if request.method == 'POST':
        arquivo_excel = request.FILES['arquivo'] # 'arquivo' é o name do input
        df = pd.read_excel(arquivo_excel)

        for index, row in df.iterrows():
            # Mapeie as colunas do Excel para os campos do seu modelo
            #Model.objects.bulk_create(objetos_a_criar, ignore_conflicts=True)
            Produtos.objects.bulk_create(
            #Produtos.objects.create(
                empresa=row['Nome_Coluna_Excel1'],
                codprod=row['Nome_Coluna_Excel2'],
                descricao=row['Nome_Coluna_Excel2'],
                data=row['Nome_Coluna_Excel2'],
                marca=row['Nome_Coluna_Excel2'],
                cor=row['Nome_Coluna_Excel2'],
                tamanho=row['Nome_Coluna_Excel2'],
                unidade=row['Nome_Coluna_Excel2'],
                fabrica=row['Nome_Coluna_Excel2'],
                precoc=row['Nome_Coluna_Excel2'],
                precov=row['Nome_Coluna_Excel2'],
                estoque=row['Nome_Coluna_Excel2'],
                reservado=row['Nome_Coluna_Excel2'],
                mostrar=row['Nome_Coluna_Excel2'],
                usuario=row['Nome_Coluna_Excel2'],
                ignore_conflicts=True

                # ... outros campos
            )
        return render(request, 'sucesso.html') # Ou redirecione
    return render(request, 'importar.html') # Sua view do formulário



            

