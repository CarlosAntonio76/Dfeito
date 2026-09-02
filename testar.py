#senha_correta = "1234"
#tentativas_restantes = 3
#tentativas_totais = 5

# Loop para as primeiras 3 tentativas
#for i in range(tentativas_restantes):
#    senha = input(f"Digite a senha (tentativas restantes: {tentativas_restantes - i}): ")
#    if senha == senha_correta:
#        print("Login bem sucedido!")
#        exit()
#    else:
#        print("Senha incorreta.")

# Loop para as últimas 2 tentativas
#for i in range(2):
#    senha = input(f"Digite a senha (tentativas restantes: {2 - i}): ")
#    if senha == senha_correta:
#        print("Login bem sucedido!")
#        exit()
#    else:
#        print("Senha incorreta.")
#
#print("Conta bloqueada.")


quant = 0
tentativas = 3

while True:

    usuario = input('Nome do usuário: ')
    senha = input('Senha')

    if usuario == 'carlos' and senha == 'carlos':
        print('Logado com sucesso')
        break
    else:
        quant = quant + 1
        tentativas -= 1
        print(f'Usuário ou senha incorretos restam {tentativas}')
        print(f'Número de tentativas ==> {quant}')
    if quant == 3:
        print('Cliente bloqueado')
        exit()

    






