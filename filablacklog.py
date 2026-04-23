class filablacklog:
    def __init__(self):
        self.dados =[]

    def enqueve(self,jogo):
        self.dados.append(jogo)
        
    def dequeve(self):
        if self.is_empty():
            return None 
        return self.dados.pop(0)
    
    def is_empty(self):
        return len(self.dados) == 0
    
    def mostra(self):
        if self.is_empty():
            print('Backlog vazio')
            return
        print('-------BACKLOG--------')
        for index, jogo in enumerate(self.dados, start= 1):
            print(f' (index) - {jogo.exibir()}')
        
def tamanho (self):
    return len(self.dados)
        