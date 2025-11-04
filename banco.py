from abc import ABC, abstractmethod
from datetime import date

class Historico:
    def __init__(self):
        self._transacoes = []

    def adicionar_transacao(self, transacao):
        self._transacoes.append(transacao)

    @property
    def transacoes(self):
        return self._transacoes

class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass

class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso = conta.depositar(self.valor)
        if sucesso:
            conta.historico.adicionar_transacao(self)
            print("\nDepósito realizado com sucesso!")
        return sucesso

class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso = conta.sacar(self.valor)
        if sucesso:
            conta.historico.adicionar_transacao(self)
            print("\nSaque realizado com sucesso!")
        return sucesso

class Cliente:
    def __init__(self, endereco):
        self._endereco = endereco
        self._contas = []

    def adicionar_conta(self, conta):
        self._contas.append(conta)

    def realizar_transacao(self, conta, transacao):
        print(f"\n--- Cliente realizando {transacao.__class__.__name__} de R${transacao.valor:.2f} ---")
        transacao.registrar(conta)

    @property
    def endereco(self):
        return self._endereco

    @property
    def contas(self):
        return self._contas

class PessoaFisica(Cliente):
    def __init__(self, nome, cpf, data_nascimento, endereco):
        super().__init__(endereco)
        self._nome = nome
        self._cpf = cpf
        self._data_nascimento = data_nascimento
    
    @property
    def nome(self):
        return self._nome
    @property
    def cpf(self):
        return self._cpf
    @property
    def data_nascimento(self):
        return self._data_nascimento

class Conta:
    def __init__(self, numero, agencia, cliente):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = agencia
        self._cliente = cliente
        self._historico = Historico()
        cliente.adicionar_conta(self)

    @property
    def saldo(self): 
        return self._saldo
    @property
    def numero(self): 
        return self._numero
    @property
    def agencia(self): 
        return self._agencia
    @property
    def cliente(self): 
        return self._cliente
    @property
    def historico(self): 
        return self._historico

    def depositar(self, valor):
        if valor <= 0:
            print("Operação falhou! O valor informado é inválido.")
            return False
        self._saldo += valor
        return True

    def sacar(self, valor):
        if valor <= 0:
            print("Operação falhou! O valor informado é inválido.")
            return False
        if self._saldo < valor:
            print("Operação falhou! Você não tem saldo suficiente.")
            return False
        self._saldo -= valor
        return True
        
    def exibir_extrato(self):
        print(f"\n================ EXTRATO - Conta {self.numero} ================")
        transacoes = self.historico.transacoes
        if not transacoes:
            print("Não foram realizadas movimentações.")
        else:
            for transacao in transacoes:
                tipo = transacao.__class__.__name__
                print(f"{tipo:<10} \t- R$ {transacao.valor:.2f}")
        print(f"\nSaldo: R$ {self.saldo:.2f}")
        print("======================================================")

class ContaCorrente(Conta):
    def __init__(self, numero, agencia, cliente, limite, limite_saques):
        super().__init__(numero, agencia, cliente)
        self._limite = limite
        self._limite_saques = limite_saques
        self._saques_realizados = 0

    def sacar(self, valor):
        excedeu_saldo = valor > (self._saldo + self._limite)
        excedeu_limite = valor > self._limite
        excedeu_saques = self._saques_realizados >= self._limite_saques

        if valor <= 0:
            print("Operação falhou! O valor informado é inválido.")
            return False
            
        if excedeu_saldo:
            print("Operação falhou! Você não tem saldo suficiente (incluindo limite).")
            return False
        
        if excedeu_limite:
            print(f"Operação falhou! O valor (R${valor:.2f}) excede o limite por saque (R${self._limite:.2f}).")
            return False

        if excedeu_saques:
            print("Operação falhou! Número máximo de saques excedido.")
            return False
        
        self._saldo -= valor
        self._saques_realizados += 1
        return True

def criar_usuario():
    nome = input("Informe seu nome: ")
    
    dianascimento = 0
    while dianascimento < 1 or dianascimento > 31:
        dianascimento = int(input("Infome o dia do seu nascimento (1-31): "))
    mesnascimento = 0
    while mesnascimento < 1 or mesnascimento > 12:
        mesnascimento = int(input("Infome o mês do seu nascimento (1-12): "))
    anonascimento = 0
    while anonascimento < 1900 or anonascimento > 2025:
        anonascimento = int(input("Informe o ano do seu nascimento (1900-2025): "))
    
    try:
        dtnascimento_obj = date(anonascimento, mesnascimento, dianascimento)
    except ValueError as e:
        print(f"\nErro: Data inválida ({e}). Operação cancelada.")
        return None

    cpf = ""
    while len(cpf) != 11 or not cpf.isdigit():
        cpf = input("Informe seu CPF (apenas números): ").strip()
        if len(cpf) != 11 or not cpf.isdigit():
            print("CPF inválido! Digite exatamente 11 números.")
            
    logradouro = input("Informe o seu logradouro: ")
    numero = input("Informe o numero da sua casa: ")
    bairro = input("Informe o seu bairro: ")
    cidade = input("Informe a sua cidade: ")
    estado = input("Informe a sigla do seu estado: ")
    endereco = f"{logradouro}, {numero} - {bairro} - {cidade}/{estado}"
    
    return {
        "nome": nome,
        "dtnascimento": dtnascimento_obj,
        "cpf": cpf,
        "endereco": endereco
    }

def criar_conta_corrente(nconta, usuario, agencia, limite, limite_saques):
    conta = ContaCorrente(
        numero=nconta,
        agencia=agencia,
        cliente=usuario,
        limite=limite,
        limite_saques=limite_saques
    )
    return conta

def buscar_usuario_por_cpf(cpf, lista_usuarios):
    for usuario in lista_usuarios:
        if usuario.cpf == cpf:
            return usuario
    return None

def buscar_conta_por_numero(numero, lista_contas):
    for conta in lista_contas:
        if conta.numero == numero:
            return conta
    return None

def adicionar_usuario(lista_usuarios):
    dados_usuario = criar_usuario()
    if dados_usuario is None:
        return

    if buscar_usuario_por_cpf(dados_usuario["cpf"], lista_usuarios):
        print("\nErro: Usuário com este CPF já cadastrado.")
    else:
        usuario_obj = PessoaFisica(
            nome=dados_usuario["nome"],
            data_nascimento=dados_usuario["dtnascimento"],
            cpf=dados_usuario["cpf"],
            endereco=dados_usuario["endereco"]
        )
        lista_usuarios.append(usuario_obj)
        print("\nUsuário criado com sucesso!")

def adicionar_conta(nconta_atual, lista_usuarios, lista_contas, agencia_padrao, limite_padrao, limite_saques_padrao):
    cpf_usuario = ""
    while len(cpf_usuario) != 11 or not cpf_usuario.isdigit():
        cpf_usuario = input("Informe seu CPF (apenas números): ").strip()
        if len(cpf_usuario) != 11 or not cpf_usuario.isdigit():
            print("CPF inválido! Digite exatamente 11 números.")
            
    usuario_encontrado = buscar_usuario_por_cpf(cpf_usuario, lista_usuarios)
    
    if usuario_encontrado:
        novo_numero_conta = nconta_atual + 1
        
        conta = criar_conta_corrente(
            nconta=novo_numero_conta,
            usuario=usuario_encontrado,
            agencia=agencia_padrao,
            limite=limite_padrao,
            limite_saques=limite_saques_padrao
        )
        lista_contas.append(conta)
        
        print("\nConta criada com sucesso!")
        print(f"   Agência: \t{conta.agencia}")
        print(f"   Conta: \t{conta.numero}")
        print(f"   Usuário: \t{conta.cliente.nome}")

        return novo_numero_conta
    else:
        print("\nCPF do usuario não encontrado. Crie um usuário primeiro.")
        return nconta_atual

def listar_usuarios(lista_usuarios):
    print("\n================ USUÁRIOS ================")
    if not lista_usuarios:
        print("Nenhum usuário cadastrado.")
    else:
        for i, usuario in enumerate(lista_usuarios):
            print(f"  --- Usuário {i+1} ---")
            print(f"   Nome: \t{usuario.nome}")
            print(f"   CPF: \t{usuario.cpf}")
            print(f"   Endereço: \t{usuario.endereco}")
    print("==========================================")
    
def listar_contas(lista_contas):
    print("\n================= CONTAS =================")
    if not lista_contas:
        print("Nenhuma conta cadastrada.")
    else:
        for conta in lista_contas:
            print(f"  --- Conta Nº {conta.numero} ---")
            print(f"   Agência: \t{conta.agencia}")
            print(f"   Titular: \t{conta.cliente.nome}")
            print(f"   CPF: \t{conta.cliente.cpf}")
            print(f"   Saldo: \tR$ {conta.saldo:.2f}")
    print("==========================================")

menu = """

[u] Criar Usuario
[c] Criar Conta
[lu] Listar Usuários
[lc] Listar Contas
[d] Depositar
[s] Sacar
[e] Extrato
[q] Sair

=> """

limite_padrao = 500.0
LIMITE_SAQUES_PADRAO = 3
AGENCIA_PADRAO = "0001"

nconta = 0
listaContas = []
listaUsuarios = []

while True:
    opcao = input(menu).lower().strip()

    if opcao == "d":
        try:
            num_conta = int(input("Informe o número da conta: "))
        except ValueError:
            print("\nErro: Número da conta inválido.")
            continue
            
        conta_alvo = buscar_conta_por_numero(num_conta, listaContas)
        
        if not conta_alvo:
            print("\nErro: Conta não encontrada.")
            continue

        while True:
            valor_digitado = input("Informe o valor do depósito: ")
            try:
                valor = float(valor_digitado)
                break
            except ValueError:
                print(f"\nErro: '{valor_digitado}' não é um número válido.\n")
        
        transacao_deposito = Deposito(valor)
        conta_alvo.cliente.realizar_transacao(conta_alvo, transacao_deposito)

    elif opcao == "s":
        try:
            num_conta = int(input("Informe o número da conta: "))
        except ValueError:
            print("\nErro: Número da conta inválido.")
            continue
            
        conta_alvo = buscar_conta_por_numero(num_conta, listaContas)
        
        if not conta_alvo:
            print("\nErro: Conta não encontrada.")
            continue
            
        while True:
            valor_digitado = input("Informe o valor do saque: ")
            try:
                valor = float(valor_digitado)
                break
            except ValueError:
                print(f"\nErro: '{valor_digitado}' não é um número válido.\n")

        transacao_saque = Saque(valor)
        conta_alvo.cliente.realizar_transacao(conta_alvo, transacao_saque)

    elif opcao == "e":
        try:
            num_conta = int(input("Informe o número da conta para ver o extrato: "))
        except ValueError:
            print("\nErro: Número da conta inválido.")
            continue
            
        conta_alvo = buscar_conta_por_numero(num_conta, listaContas)
        
        if not conta_alvo:
            print("\nErro: Conta não encontrada.")
        else:
            conta_alvo.exibir_extrato()

    elif opcao == "u":
        adicionar_usuario(listaUsuarios)
    
    elif opcao == "c":
        nconta = adicionar_conta(
            nconta, 
            listaUsuarios, 
            listaContas,
            AGENCIA_PADRAO,
            limite_padrao,
            LIMITE_SAQUES_PADRAO
        )

    elif opcao == "lu":
        listar_usuarios(listaUsuarios)
        
    elif opcao == "lc":
        listar_contas(listaContas)

    elif opcao == "q":
        print("\nSaindo do sistema... Obrigado!")
        break

    else:
        print("Operação inválida, por favor selecione novamente a operação desejada.")