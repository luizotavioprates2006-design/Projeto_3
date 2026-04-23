class Pilharecentes:
    def __init__(self, limite = 20):
        self.dados = []
        self.limite = limite
        
    def push(self,jogo):
        indice = -1
        for i in range(len(self.dados)):
            if self.dados[i].id = jogos.id:
                 indice = i
                 break     
        if indice != -1:
            self.dados.pop()

        self.dados.append(jogo)
        if len(self.dados) > self.limite:
            self.dados.pop(0)

        def pop(self):
            if self