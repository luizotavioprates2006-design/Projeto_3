from datetime import datetime

class SessaoJogo:
    def __init__(self, jogo, tempo_jogado, tempo_total):
        self.jogo = jogo
        self.tempo_jogado = tempo_jogado
        self.data_sessao = datetime.now().strftime('%Y-%m-%d %H:%M')
        self.percentual_simulado = 0.0
        self.status = self._calcular_status(tempo_total)

    def _calcular_status(self, tempo_total):
        if tempo_total < 2:
            return 'iniciado'
        elif tempo_total < 10:
            return 'em andamento'
        elif tempo_total < 20:
            return 'muito jogado'
        else:
            return 'concluido simbolicamente'

    def exibir(self):
        print(f'{self.jogo.titulo};{self.tempo_jogado};{self.data_sessao};{self.status}')