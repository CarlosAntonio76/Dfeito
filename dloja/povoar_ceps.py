# Teste - Pode apagar
import os
import django

# Configura o ambiente do Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings') # Ajuste se o nome do seu projeto não for 'core'
django.setup()

from dloja.models import EnderecoCEP

def rodar():
    # Lista de CEPs reais para cadastrar no seu banco local
    ceps_reais = [
        {
            "cep": "36576022",
            "logradouro": "Avenida Governador Ozanam Coelho",
            "bairro": "Silvestre",
            "localidade": "Viçosa",
            "uf": "MG"
        },
        {
            "cep": "36570000",
            "logradouro": "",
            "bairro": "",
            "localidade": "Viçosa",
            "uf": "MG"
        },
        {
            "cep": "30140010",
            "logradouro": "Rua Sergipe",
            "bairro": "Funcionários",
            "localidade": "Belo Horizonte",
            "uf": "MG"
        }
    ]

    for dados in ceps_reais:
        obj, created = EnderecoCEP.objects.get_or_create(
            cep=dados["cep"],
            defaults={
                "logradouro": dados["logradouro"],
                "bairro": dados["bairro"],
                "localidade": dados["localidade"],
                "uf": dados["uf"]
            }
        )
        if created:
            print(f"CEP {dados['cep']} cadastrado com sucesso!")
        else:
            print(f"CEP {dados['cep']} já existia no banco.")

if __name__ == '__main__':
    rodar()
