import os
from datetime import datetime

from jogo import Jogo
from filablacklog import filablacklog
from pilharecentes import PilhaRecentes
from sessaojogo import SessaoJogo


class SteamPy:
    def __init__(self):
        self.catalogo = []
        self.indice_jogos = {}
        self.backlog = filablacklog()
        self.recentes = PilhaRecentes(limite=20)
        self.historico = []
        self.tempo_acumulado = {}
        self.recomendacoes = []

    # -------------------------------------------------------
    # PARTE 1 - Carregamento do catalogo
    # -------------------------------------------------------
    def carregar_jogos(self, nome_arquivo):
        if not os.path.exists(nome_arquivo):
            print(f'Arquivo {nome_arquivo} nao encontrado.')
            return
        self.catalogo = []
        self.indice_jogos = {}
        id_contador = 1
        linhas_invalidas = 0
        with open(nome_arquivo, 'r', encoding='utf-8') as f:
            cabecalho = True
            for linha in f:
                if cabecalho:
                    cabecalho = False
                    continue
                linha = linha.strip()
                if not linha:
                    continue
                partes = linha.split(',')
                if len(partes) < 13:
                    linhas_invalidas += 1
                    continue
                try:
                    titulo       = partes[1].strip()
                    console      = partes[2].strip()
                    genero       = partes[3].strip()
                    publisher    = partes[4].strip()
                    developer    = partes[5].strip()
                    critic_score = float(partes[6].strip()) if partes[6].strip() else 0.0
                    total_sales  = float(partes[7].strip()) if partes[7].strip() else 0.0
                    na_sales     = float(partes[8].strip()) if partes[8].strip() else 0.0
                    jp_sales     = float(partes[9].strip()) if partes[9].strip() else 0.0
                    pal_sales    = float(partes[10].strip()) if partes[10].strip() else 0.0
                    other_sales  = float(partes[11].strip()) if partes[11].strip() else 0.0
                    release_date = partes[12].strip()

                    jogo = Jogo(id_contador, titulo, console, genero,
                                publisher, developer, critic_score,
                                total_sales, na_sales, jp_sales,
                                pal_sales, other_sales, release_date)
                    self.catalogo.append(jogo)
                    self.indice_jogos[id_contador] = jogo
                    id_contador += 1
                except Exception:
                    linhas_invalidas += 1
                    continue
        print(f'Catalogo carregado: {len(self.catalogo)} jogos ({linhas_invalidas} linhas invalidas ignoradas).')

    # -------------------------------------------------------
    # PARTE 2 - Busca, filtros e ordenacao
    # -------------------------------------------------------
    def listar_jogos(self, jogos=None, limite=20):
        lista = jogos if jogos is not None else self.catalogo
        if not lista:
            print('Nenhum jogo para exibir.')
            return
        print(f'\nExibindo {min(limite, len(lista))} de {len(lista)} jogos:')
        print('-' * 60)
        for jogo in lista[:limite]:
            nota = jogo.critic_score if jogo.critic_score else 'N/A'
            print(f'[{jogo.id}] {jogo.titulo} | {jogo.console} | {jogo.genero} | Nota: {nota} | Vendas: {jogo.total_sales}M')
        if len(lista) > limite:
            print(f'... e mais {len(lista) - limite} jogos.')

    def buscar_jogo_por_nome(self, termo):
        termo = termo.lower()
        resultado = [j for j in self.catalogo if termo in j.titulo.lower()]
        print(f'\n{len(resultado)} jogo(s) encontrado(s) para "{termo}":')
        self.listar_jogos(resultado)
        return resultado

    def filtrar_por_genero(self, genero):
        resultado = [j for j in self.catalogo if j.genero.lower() == genero.lower()]
        print(f'\n{len(resultado)} jogo(s) do genero "{genero}":')
        self.listar_jogos(resultado)
        return resultado

    def filtrar_por_console(self, console):
        resultado = [j for j in self.catalogo if j.console.lower() == console.lower()]
        print(f'\n{len(resultado)} jogo(s) para o console "{console}":')
        self.listar_jogos(resultado)
        return resultado

    def filtrar_por_nota(self, nota_minima):
        resultado = [j for j in self.catalogo if j.critic_score >= nota_minima]
        print(f'\n{len(resultado)} jogo(s) com nota >= {nota_minima}:')
        self.listar_jogos(resultado)
        return resultado

    def filtrar_por_vendas(self, vendas_minimas):
        resultado = [j for j in self.catalogo if j.total_sales >= vendas_minimas]
        print(f'\n{len(resultado)} jogo(s) com vendas >= {vendas_minimas}M:')
        self.listar_jogos(resultado)
        return resultado

    def filtrar_por_publisher(self, publisher):
        resultado = [j for j in self.catalogo if j.publisher.lower() == publisher.lower()]
        print(f'\n{len(resultado)} jogo(s) da publisher "{publisher}":')
        self.listar_jogos(resultado)
        return resultado

    def ordenar_jogos(self, criterio):
        criterios = {
            '1': (lambda j: j.titulo.lower(),  False, 'Titulo'),
            '2': (lambda j: j.critic_score,    True,  'Nota'),
            '3': (lambda j: j.total_sales,     True,  'Vendas Totais'),
            '4': (lambda j: j.release_date,    False, 'Data de Lancamento'),
            '5': (lambda j: j.console.lower(), False, 'Console'),
            '6': (lambda j: j.genero.lower(),  False, 'Genero'),
        }
        if criterio not in criterios:
            print('Criterio invalido.')
            return self.catalogo
        key_func, reverso, nome = criterios[criterio]
        ordenado = sorted(self.catalogo, key=key_func, reverse=reverso)
        print(f'\nCatalogo ordenado por {nome}:')
        self.listar_jogos(ordenado)
        return ordenado

    # -------------------------------------------------------
    # PARTE 3 - Backlog (fila)
    # -------------------------------------------------------
    def adicionar_ao_backlog(self, jogo):
        self.backlog.enqueve(jogo)
        print(f'"{jogo.titulo}" adicionado ao backlog.')

    def mostrar_backlog(self):
        self.backlog.mostra()

    def jogar_proximo(self):
        if self.backlog.is_empty():
            print('Backlog vazio! Adicione jogos primeiro.')
            return None
        jogo = self.backlog.dequeve()
        print(f'\nIniciando: {jogo.titulo} ({jogo.console})')
        self.recentes.push(jogo)
        tempo = self._solicitar_tempo()
        self._registrar_sessao_interna(jogo, tempo)
        return jogo

    def salvar_backlog(self):
        try:
            with open('backlog.csv', 'w', encoding='utf-8') as f:
                for jogo in self.backlog.dados:
                    # Usa o método que você criou em jogo.py
                    f.write(jogo.linha_backlog() + '\n')
            print("Backlog salvo com sucesso.")
        except Exception as e:
            print(f"Erro ao salvar backlog: {e}")

    def registrar_sessao(self, jogo, tempo):
        
        if jogo.id not in self.tempo_acumulado:
            self.tempo_acumulado[jogo.id] = 0.0
        
        self.tempo_acumulado[jogo.id] += tempo
        
        nova_sessao = SessaoJogo(jogo, tempo, self.tempo_acumulado[jogo.id])
        self.historico.append(nova_sessao)
        
        self.recentes.push(jogo)
        print(f"Sessão registrada! Status atual: {nova_sessao.status}")

    def carregar_backlog(self):
        if not os.path.exists('backlog.txt'):
            return
        with open('backlog.txt', 'r', encoding='utf-8') as f:
            linhas = f.readlines()
        if len(linhas) <= 1:
            return
        self.backlog = filablacklog()
        for linha in linhas[1:]:
            linha = linha.strip()
            if not linha:
                continue
            partes = linha.split(';')
            try:
                id_jogo = int(partes[0])
                if id_jogo in self.indice_jogos:
                    self.backlog.enqueve(self.indice_jogos[id_jogo])
            except Exception:
                continue
        print(f'Backlog carregado: {self.backlog.tamanho()} jogo(s).')

    # -------------------------------------------------------
    # PARTE 4 - Jogos recentes (pilha)
    # -------------------------------------------------------
    def mostrar_recentes(self):
        self.recentes.mostrar()

    def retomar_ultimo_jogo(self):
        jogo = self.recentes.topo()
        if jogo is None:
            print('Nenhum jogo recente para retomar.')
            return
        print(f'\nRetomando: {jogo.titulo} ({jogo.console})')
        self.recentes.push(jogo)
        tempo = self._solicitar_tempo()
        self._registrar_sessao_interna(jogo, tempo)

    def salvar_recentes(self):
        with open('recentes.txt', 'w', encoding='utf-8') as f:
            f.write('id;titulo;console\n')
            for jogo in self.recentes.dados:
                f.write(jogo.linha_recentes() + '\n')

    def carregar_recentes(self):
        if not os.path.exists('recentes.txt'):
            return
        with open('recentes.txt', 'r', encoding='utf-8') as f:
            linhas = f.readlines()
        if len(linhas) <= 1:
            return
        self.recentes = PilhaRecentes(limite=20)
        for linha in linhas[1:]:
            linha = linha.strip()
            if not linha:
                continue
            partes = linha.split(';')
            try:
                id_jogo = int(partes[0])
                if id_jogo in self.indice_jogos:
                    self.recentes.push(self.indice_jogos[id_jogo])
            except Exception:
                continue
        print(f'Recentes carregados: {self.recentes.tamanho()} jogo(s).')

    # -------------------------------------------------------
    # PARTE 5 - Simulacao de tempo de jogo
    # -------------------------------------------------------
    def _solicitar_tempo(self):
        while True:
            try:
                horas = float(input('Quantas horas jogou nessa sessao? '))
                if horas < 0:
                    print('Valor invalido.')
                    continue
                return horas
            except ValueError:
                print('Digite um numero valido.')

    def _calcular_status(self, tempo_total):
        if tempo_total < 2:
            return 'iniciado'
        elif tempo_total < 10:
            return 'em andamento'
        elif tempo_total < 20:
            return 'muito jogado'
        else:
            return 'concluido simbolicamente'

    def _registrar_sessao_interna(self, jogo, tempo):
        if jogo.id not in self.tempo_acumulado:
            self.tempo_acumulado[jogo.id] = 0.0
        self.tempo_acumulado[jogo.id] += tempo
        tempo_total = self.tempo_acumulado[jogo.id]

        sessao = SessaoJogo(jogo, tempo, tempo_total)
        self.historico.append(sessao)

        print(f'\nSessao registrada!')
        print(f'  Tempo nessa sessao: {tempo}h')
        print(f'  Tempo total em "{jogo.titulo}": {tempo_total}h')
        print(f'  Status: {sessao.status}')

        self.salvar_historico()

    def registrar_sessao(self, jogo, tempo):
        self._registrar_sessao_interna(jogo, tempo)

    # -------------------------------------------------------
    # PARTE 6 - Historico completo de sessoes
    # -------------------------------------------------------
    def mostrar_historico(self):
        if not self.historico:
            print('Nenhuma sessao registrada ainda.')
            return
        print('\n------HISTORICO COMPLETO------')
        for i, sessao in enumerate(self.historico, start=1):
            tempo_total = self.tempo_acumulado.get(sessao.jogo.id, sessao.tempo_jogado)
            print(f'{i}. {sessao.jogo.titulo} | Sessao: {sessao.tempo_jogado}h | Total: {tempo_total}h | Status: {sessao.status} | Data: {sessao.data_sessao}')

    def salvar_historico(self):
        with open('historico_jogo.txt', 'w', encoding='utf-8') as f:
            f.write('titulo;tempo_sessao;tempo_total;status\n')
            for sessao in self.historico:
                tempo_total = self.tempo_acumulado.get(sessao.jogo.id, sessao.tempo_jogado)
                f.write(f'{sessao.jogo.titulo};{sessao.tempo_jogado};{tempo_total};{sessao.status}\n')

    def carregar_historico(self):
        if not os.path.exists('historico_jogo.txt'):
            return
        with open('historico_jogo.txt', 'r', encoding='utf-8') as f:
            linhas = f.readlines()
        if len(linhas) <= 1:
            return
        for linha in linhas[1:]:
            linha = linha.strip()
            if not linha:
                continue
            partes = linha.split(';')
            if len(partes) < 4:
                continue
            titulo = partes[0]
            try:
                tempo_total = float(partes[2])
                for jogo in self.catalogo:
                    if jogo.titulo == titulo:
                        self.tempo_acumulado[jogo.id] = tempo_total
                        break
            except Exception:
                continue
        print(f'Historico carregado: {len(self.tempo_acumulado)} jogo(s) com tempo registrado.')

    # -------------------------------------------------------
    # PARTE 7 - Recomendacao por multiplos fatores
    # -------------------------------------------------------
    def recomendar_jogos(self):
        if not self.tempo_acumulado:
            print('Jogue alguns jogos primeiro para receber recomendacoes.')
            return []

        contagem_genero = {}
        contagem_console = {}
        notas_jogadas = []

        ids_jogados  = set(self.tempo_acumulado.keys())
        ids_backlog  = set(j.id for j in self.backlog.dados)
        ids_muito    = set(id for id, t in self.tempo_acumulado.items() if t >= 10)

        for id_jogo in self.tempo_acumulado:
            if id_jogo in self.indice_jogos:
                jogo = self.indice_jogos[id_jogo]
                contagem_genero[jogo.genero]   = contagem_genero.get(jogo.genero, 0) + 1
                contagem_console[jogo.console] = contagem_console.get(jogo.console, 0) + 1
                if jogo.critic_score:
                    notas_jogadas.append(jogo.critic_score)

        if not contagem_genero:
            print('Sem dados suficientes para recomendar.')
            return []

        genero_fav  = max(contagem_genero,  key=contagem_genero.get)
        console_fav = max(contagem_console, key=contagem_console.get)
        nota_media  = sum(notas_jogadas) / len(notas_jogadas) if notas_jogadas else 7.0

        print(f'\n--- CRITERIOS DE RECOMENDACAO ---')
        print(f'  Genero favorito : {genero_fav}')
        print(f'  Console favorito: {console_fav}')
        print(f'  Nota media      : {nota_media:.1f}')
        print(f'  Regra: jogos de {genero_fav} no {console_fav} com nota >= {nota_media:.1f}, nao jogados e fora do backlog.')
        print('-' * 40)

        candidatos = []
        for jogo in self.catalogo:
            if jogo.id in ids_muito:
                continue
            if jogo.id in ids_backlog:
                continue
            if jogo.genero == genero_fav and jogo.console == console_fav and jogo.critic_score >= nota_media:
                candidatos.append(jogo)

        if len(candidatos) < 5:
            for jogo in self.catalogo:
                if jogo in candidatos:
                    continue
                if jogo.id in ids_muito or jogo.id in ids_backlog:
                    continue
                if jogo.genero == genero_fav and jogo.critic_score >= nota_media:
                    candidatos.append(jogo)

        candidatos = sorted(candidatos, key=lambda j: j.critic_score, reverse=True)[:10]
        self.recomendacoes = candidatos

        if not candidatos:
            print('Nenhuma recomendacao encontrada.')
        else:
            print(f'{len(candidatos)} recomendacao(oes):')
            self.listar_jogos(candidatos, limite=10)

        return candidatos

    # -------------------------------------------------------
    # PARTE 8 - Ranking pessoal
    # -------------------------------------------------------
    def gerar_ranking_pessoal(self):
        if not self.tempo_acumulado:
            print('Nenhuma sessao registrada ainda.')
            return

        print('\n========== RANKING PESSOAL ==========')

        print('\n--- TOP JOGOS MAIS JOGADOS ---')
        jogos_tempo = [(self.indice_jogos[id], t)
                       for id, t in self.tempo_acumulado.items()
                       if id in self.indice_jogos]
        jogos_tempo.sort(key=lambda x: x[1], reverse=True)
        for i, (jogo, tempo) in enumerate(jogos_tempo[:10], start=1):
            print(f'  {i}. {jogo.titulo} ({jogo.console}) - {tempo}h')

        print('\n--- GENEROS MAIS JOGADOS ---')
        contagem_genero = {}
        for id_jogo in self.tempo_acumulado:
            if id_jogo in self.indice_jogos:
                g = self.indice_jogos[id_jogo].genero
                contagem_genero[g] = contagem_genero.get(g, 0) + self.tempo_acumulado[id_jogo]
        for i, (genero, tempo) in enumerate(sorted(contagem_genero.items(), key=lambda x: x[1], reverse=True), start=1):
            print(f'  {i}. {genero} - {tempo}h')

        print('\n--- CONSOLES MAIS JOGADOS ---')
        contagem_console = {}
        for id_jogo in self.tempo_acumulado:
            if id_jogo in self.indice_jogos:
                c = self.indice_jogos[id_jogo].console
                contagem_console[c] = contagem_console.get(c, 0) + self.tempo_acumulado[id_jogo]
        for i, (console, tempo) in enumerate(sorted(contagem_console.items(), key=lambda x: x[1], reverse=True), start=1):
            print(f'  {i}. {console} - {tempo}h')

        print('\n--- MELHOR AVALIADOS (JA JOGADOS) ---')
        jogos_nota = [(self.indice_jogos[id], self.indice_jogos[id].critic_score)
                      for id in self.tempo_acumulado
                      if id in self.indice_jogos and self.indice_jogos[id].critic_score]
        jogos_nota.sort(key=lambda x: x[1], reverse=True)
        for i, (jogo, nota) in enumerate(jogos_nota[:10], start=1):
            print(f'  {i}. {jogo.titulo} - Nota: {nota}')

    # -------------------------------------------------------
    # PARTE 9 - Dashboard estilo Steam
    # -------------------------------------------------------
    def exibir_dashboard(self):
        print('\n' + '=' * 50)
        print('          STEAMPY - DASHBOARD')
        print('=' * 50)

        total_sessoes = len(self.historico)
        tempo_total   = sum(self.tempo_acumulado.values())
        media_sessao  = tempo_total / total_sessoes if total_sessoes else 0

        jogo_mais_jogado = '---'
        if self.tempo_acumulado:
            id_top = max(self.tempo_acumulado, key=self.tempo_acumulado.get)
            if id_top in self.indice_jogos:
                jogo_mais_jogado = self.indice_jogos[id_top].titulo

        genero_fav  = '---'
        console_fav = '---'
        contagem_genero  = {}
        contagem_console = {}
        for id_jogo in self.tempo_acumulado:
            if id_jogo in self.indice_jogos:
                j = self.indice_jogos[id_jogo]
                contagem_genero[j.genero]   = contagem_genero.get(j.genero, 0) + 1
                contagem_console[j.console] = contagem_console.get(j.console, 0) + 1
        if contagem_genero:
            genero_fav  = max(contagem_genero,  key=contagem_genero.get)
        if contagem_console:
            console_fav = max(contagem_console, key=contagem_console.get)

        notas = [self.indice_jogos[id].critic_score
                 for id in self.tempo_acumulado
                 if id in self.indice_jogos and self.indice_jogos[id].critic_score]
        nota_media = sum(notas) / len(notas) if notas else 0

        iniciados    = sum(1 for t in self.tempo_acumulado.values() if t < 2)
        em_andamento = sum(1 for t in self.tempo_acumulado.values() if 2 <= t < 10)
        muito_jogado = sum(1 for t in self.tempo_acumulado.values() if 10 <= t < 20)
        concluidos   = sum(1 for t in self.tempo_acumulado.values() if t >= 20)

        jogo_mais_popular = '---'
        if self.tempo_acumulado:
            jogados_vendas = [(self.indice_jogos[id], self.indice_jogos[id].total_sales)
                              for id in self.tempo_acumulado if id in self.indice_jogos]
            if jogados_vendas:
                jogo_mais_popular = max(jogados_vendas, key=lambda x: x[1])[0].titulo

        jogo_melhor_nota = '---'
        if notas:
            ids_com_nota = [id for id in self.tempo_acumulado
                            if id in self.indice_jogos and self.indice_jogos[id].critic_score]
            if ids_com_nota:
                id_melhor = max(ids_com_nota, key=lambda id: self.indice_jogos[id].critic_score)
                jogo_melhor_nota = self.indice_jogos[id_melhor].titulo

        print(f'  Jogos no catalogo      : {len(self.catalogo)}')
        print(f'  Jogos no backlog       : {self.backlog.tamanho()}')
        print(f'  Jogos recentes         : {self.recentes.tamanho()}')
        print(f'  Sessoes jogadas        : {total_sessoes}')
        print(f'  Tempo total jogado     : {tempo_total:.1f}h')
        print(f'  Media por sessao       : {media_sessao:.1f}h')
        print(f'  Jogo mais jogado       : {jogo_mais_jogado}')
        print(f'  Genero favorito        : {genero_fav}')
        print(f'  Console favorito       : {console_fav}')
        print(f'  Nota media (jogados)   : {nota_media:.1f}')
        print(f'  Iniciados              : {iniciados}')
        print(f'  Em andamento           : {em_andamento}')
        print(f'  Muito jogados          : {muito_jogado}')
        print(f'  Concluidos simbolic.   : {concluidos}')
        print(f'  Recomendacoes dispon.  : {len(self.recomendacoes)}')
        print(f'  Jogo mais popular      : {jogo_mais_popular}')
        print(f'  Melhor nota jogado     : {jogo_melhor_nota}')
        print('=' * 50)