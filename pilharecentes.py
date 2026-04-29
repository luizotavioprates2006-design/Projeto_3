class PilhaRecentes:
    def __init__(self, limite=20):
        self.dados = []
        self.limite = limite

    def push(self, jogo):
        # Se o jogo já existe na pilha, removemos para reinseri-lo no topo
        for i in range(len(self.dados)):
            if self.dados[i].id == jogo.id:
                self.dados.pop(i)
                break

        self.dados.append(jogo)

        # Mantém apenas os últimos 'n' jogos
        if len(self.dados) > self.limite:
            self.dados.pop(0)

    def pop(self):
        if self.is_empty():
            return None
        return self.dados.pop()
    
    def topo(self):
        if self.is_empty():
            return None
        return self.dados[-1]
    
    def is_empty(self):
        return len(self.dados) == 0
    
    def tamanho(self):
        return len(self.dados)
    
    def mostrar(self):
        if self.is_empty():
            print('Nenhum jogo recente.')
            return
        print('\n------- JOGOS RECENTES (Topo é o último jogado) -------')
        # Mostra do mais recente para o mais antigo
        for i in range(len(self.dados) - 1, -1, -1):
            self.dados[i].exibir()