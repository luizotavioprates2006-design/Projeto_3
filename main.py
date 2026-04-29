from steampy import SteamPy

sistema = SteamPy()


def menu():
    print('\n' + '=' * 45)
    print('        STEAMPY - MENU PRINCIPAL')
    print('=' * 45)
    print(' 1.  Carregar catalogo')
    print(' 2.  Listar jogos')
    print(' 3.  Buscar jogo por nome')
    print(' 4.  Filtrar por genero')
    print(' 5.  Filtrar por console')
    print(' 6.  Filtrar por nota minima')
    print(' 7.  Filtrar por vendas minimas')
    print(' 8.  Filtrar por publisher')
    print(' 9.  Ordenar catalogo')
    print('10.  Adicionar jogo ao backlog')
    print('11.  Ver backlog')
    print('12.  Jogar proximo do backlog')
    print('13.  Ver jogos recentes')
    print('14.  Retomar ultimo jogo')
    print('15.  Registrar tempo de jogo')
    print('16.  Ver historico completo')
    print('17.  Ver recomendacoes')
    print('18.  Ver ranking pessoal')
    print('19.  Ver dashboard')
    print('20.  Salvar backlog')
    print('21.  Sair')
    print('=' * 45)


def selecionar_jogo_por_id():
    try:
        id_jogo = int(input('Digite o ID do jogo: '))
        if id_jogo in sistema.indice_jogos:
            return sistema.indice_jogos[id_jogo]
        else:
            print('ID nao encontrado.')
            return None
    except ValueError:
        print('ID invalido.')
        return None


def main():
    print('\nBem-vindo ao SteamPy!')
    sistema.carregar_jogos('dataset.csv')
    sistema.carregar_backlog()
    sistema.carregar_recentes()
    sistema.carregar_historico()

    while True:
        menu()
        opcao = input('Escolha uma opcao: ').strip()

        if opcao == '1':
            nome = input('Nome do arquivo (Enter para dataset.csv): ').strip()
            if not nome:
                nome = 'dataset.csv'
            sistema.carregar_jogos(nome)

        elif opcao == '2':
            try:
                limite = int(input('Quantos jogos exibir? (padrao 20): ') or '20')
            except ValueError:
                limite = 20
            sistema.listar_jogos(limite=limite)

        elif opcao == '3':
            termo = input('Digite parte do titulo: ').strip()
            if termo:
                sistema.buscar_jogo_por_nome(termo)

        elif opcao == '4':
            print('Generos disponiveis: Action, Action-Adventure, Adventure, Fighting,')
            print('  MMO, Misc, Music, Party, Platform, Puzzle, Racing,')
            print('  Role-Playing, Sandbox, Shooter, Simulation, Sports, Strategy')
            genero = input('Digite o genero: ').strip()
            if genero:
                sistema.filtrar_por_genero(genero)

        elif opcao == '5':
            console = input('Digite o console (ex: PS4, X360, PC): ').strip()
            if console:
                sistema.filtrar_por_console(console)

        elif opcao == '6':
            try:
                nota = float(input('Nota minima (0-10): '))
                sistema.filtrar_por_nota(nota)
            except ValueError:
                print('Valor invalido.')

        elif opcao == '7':
            try:
                vendas = float(input('Vendas minimas em milhoes: '))
                sistema.filtrar_por_vendas(vendas)
            except ValueError:
                print('Valor invalido.')

        elif opcao == '8':
            publisher = input('Nome da publisher: ').strip()
            if publisher:
                sistema.filtrar_por_publisher(publisher)

        elif opcao == '9':
            print('Ordenar por:')
            print('  1 - Titulo')
            print('  2 - Nota (maior primeiro)')
            print('  3 - Vendas Totais (maior primeiro)')
            print('  4 - Data de Lancamento')
            print('  5 - Console')
            print('  6 - Genero')
            criterio = input('Escolha: ').strip()
            sistema.ordenar_jogos(criterio)

        elif opcao == '10':
            if not sistema.catalogo:
                print('Catalogo vazio. Carregue primeiro (opcao 1).')
                continue
            termo = input('Digite parte do nome do jogo: ').strip()
            if termo:
                resultado = sistema.buscar_jogo_por_nome(termo)
                if resultado:
                    jogo = selecionar_jogo_por_id()
                    if jogo:
                        sistema.adicionar_ao_backlog(jogo)

        elif opcao == '11':
            sistema.mostrar_backlog()

        elif opcao == '12':
            jogo_proximo = sistema.backlog.dequeue()
            if jogo_proximo:
                print(f'A iniciar: {jogo_proximo.titulo}')
                try:
                    tempo = float(input('Quantas horas vai jogar agora? '))
                    sistema.registrar_sessao(jogo_proximo, tempo)
                except ValueError:
                    print('Valor inválido, mas o jogo foi removido do backlog.')
            else:
                print('Não há jogos no backlog.')

        elif opcao == '13':
            sistema.mostrar_recentes()

        elif opcao == '14':
            sistema.retomar_ultimo_jogo()

        elif opcao == '15':
            if not sistema.catalogo:
                print('Catalogo vazio. Carregue primeiro (opcao 1).')
                continue
            termo = input('Busque o jogo pelo nome: ').strip()
            if termo:
                resultado = sistema.buscar_jogo_por_nome(termo)
                if resultado:
                    jogo = selecionar_jogo_por_id()
                    if jogo:
                        sistema.recentes.push(jogo)
                        try:
                            tempo = float(input('Quantas horas jogou nessa sessao? '))
                            sistema.registrar_sessao(jogo, tempo)
                        except ValueError:
                            print('Valor invalido.')

        elif opcao == '16':
            sistema.mostrar_historico()

        elif opcao == '17':
            sistema.recomendar_jogos()

        elif opcao == '18':
            sistema.gerar_ranking_pessoal()

        elif opcao == '19':
            sistema.exibir_dashboard()

        elif opcao == '20':
            sistema.salvar_backlog()
            sistema.salvar_recentes()
            sistema.salvar_historico()

        elif opcao == '21':
            sistema.salvar_backlog()
            sistema.salvar_recentes()
            sistema.salvar_historico()
            print('Dados salvos. Ate a proxima!')
            break

        else:
            print('Opcao invalida. Tente novamente.')


if __name__ == '__main__':
    main()