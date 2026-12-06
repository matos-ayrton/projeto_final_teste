from servicos.gerenciador_equipes import GerenciadorEquipes
from servicos.gerenciador_campeonatos import GerenciadorCampeonatos
from servicos.gerenciador_partidas import GerenciadorPartidas
from servicos.gerenciador_classificacao import Classificacao
from servicos.gerenciador_simulador import Simulador
from servicos.resultados import ImportadorResultados
from integracoes.api_resultados import APIResultados


class LigaManager:

    def __init__(self):
        self.gerenciador_equipes = GerenciadorEquipes()

        self.gerenciador_campeonatos = GerenciadorCampeonatos(
            gerenciador_equipes=self.gerenciador_equipes
        )

        self.gerenciador_partidas = GerenciadorPartidas(
            gerenciador_campeonatos=self.gerenciador_campeonatos
        )

        self.classificacao = Classificacao(
            self.gerenciador_equipes,
            self.gerenciador_campeonatos,
            self.gerenciador_partidas
        )

        self.simulador = Simulador(
            self.gerenciador_partidas,
            self.classificacao
        )

        self.api_resultados = APIResultados()

        self.importador = ImportadorResultados(
            self.gerenciador_partidas,
            self.gerenciador_campeonatos,
            self.api_resultados
        )

    # =========================================================
    # MÉTODOS AUXILIARES
    # =========================================================

    def exibir_titulo(self, titulo):
        print("\n" + "=" * 65)
        print(titulo.center(65))
        print("=" * 65)

    def ler_inteiro(self, mensagem, padrao=None):
        while True:
            entrada = input(mensagem).strip()

            if not entrada and padrao is not None:
                return padrao

            try:
                return int(entrada)

            except ValueError:
                print("Informe um número inteiro válido.")

    def obter_nome_equipe(self, id_time):
        equipe = self.gerenciador_equipes.consultar_equipe(
            id_time
        )

        if equipe is None:
            return f"Equipe {id_time}"

        return equipe.nome_time

    def selecionar_campeonato(self):
        campeonatos = (
            self.gerenciador_campeonatos.listar_campeonatos()
        )

        if not campeonatos:
            raise ValueError("Nenhum campeonato cadastrado.")

        self.exibir_campeonatos()

        id_campeonato = self.ler_inteiro(
            "\nID do campeonato: "
        )

        campeonato = (
            self.gerenciador_campeonatos
            .consultar_campeonato(id_campeonato)
        )

        if campeonato is None:
            raise ValueError("Campeonato não encontrado.")

        return id_campeonato

    def ler_resultado(self, partida=None):
        def valor_padrao(campo):
            if partida is None:
                return 0

            return getattr(partida, campo)

        return {
            "gols_mandante": self.ler_inteiro(
                "Gols do mandante: "
            ),

            "gols_visitante": self.ler_inteiro(
                "Gols do visitante: "
            ),

            "amarelos_mandante": self.ler_inteiro(
                "Amarelos do mandante [Enter mantém padrão]: ",
                valor_padrao("amarelos_mandante")
            ),

            "amarelos_visitante": self.ler_inteiro(
                "Amarelos do visitante [Enter mantém padrão]: ",
                valor_padrao("amarelos_visitante")
            ),

            "vermelhos_mandante": self.ler_inteiro(
                "Vermelhos do mandante [Enter mantém padrão]: ",
                valor_padrao("vermelhos_mandante")
            ),

            "vermelhos_visitante": self.ler_inteiro(
                "Vermelhos do visitante [Enter mantém padrão]: ",
                valor_padrao("vermelhos_visitante")
            )
        }

    # =========================================================
    # RF01 - GERENCIAR EQUIPES
    # =========================================================

    def exibir_equipes(self):
        equipes = self.gerenciador_equipes.listar_equipes()

        if not equipes:
            print("Nenhuma equipe cadastrada.")
            return

        print(f"\n{'ID':<6}{'Nome':<30}{'Sigla':<10}{'UF':<5}")
        print("-" * 51)

        for equipe in equipes:
            print(
                f"{equipe.id_time:<6}"
                f"{equipe.nome_time:<30}"
                f"{equipe.sigla_time:<10}"
                f"{equipe.estado_time:<5}"
            )

    def menu_equipes(self):
        while True:
            self.exibir_titulo("GERENCIAR EQUIPES")

            print("1 - Cadastrar equipe")
            print("2 - Consultar equipe")
            print("3 - Listar equipes")
            print("4 - Atualizar equipe")
            print("5 - Excluir equipe")
            print("0 - Voltar")

            opcao = input("\nSelecione uma opção: ").strip()

            try:
                if opcao == "1":
                    nome = input("Nome da equipe: ")
                    sigla = input("Sigla: ")
                    estado = input("UF: ")

                    equipe = (
                        self.gerenciador_equipes
                        .cadastrar_equipe(nome, sigla, estado)
                    )

                    print(
                        f"Equipe cadastrada com sucesso! "
                        f"ID: {equipe.id_time}"
                    )

                elif opcao == "2":
                    id_time = self.ler_inteiro("ID da equipe: ")

                    equipe = (
                        self.gerenciador_equipes
                        .consultar_equipe(id_time)
                    )

                    if equipe is None:
                        raise ValueError("Equipe não encontrada.")

                    print(f"ID: {equipe.id_time}")
                    print(f"Nome: {equipe.nome_time}")
                    print(f"Sigla: {equipe.sigla_time}")
                    print(f"UF: {equipe.estado_time}")

                elif opcao == "3":
                    self.exibir_equipes()

                elif opcao == "4":
                    self.exibir_equipes()

                    id_time = self.ler_inteiro("ID da equipe: ")
                    nome = input("Novo nome: ")
                    sigla = input("Nova sigla: ")
                    estado = input("Nova UF: ")

                    self.gerenciador_equipes.atualizar_equipe(
                        id_time, nome, sigla, estado
                    )

                    print("Equipe atualizada com sucesso!")

                elif opcao == "5":
                    self.exibir_equipes()

                    id_time = self.ler_inteiro("ID da equipe: ")

                    confirmacao = input(
                        "Confirma a exclusão? (S/N): "
                    ).strip().upper()

                    if confirmacao == "S":
                        self.gerenciador_equipes.excluir_equipe(
                            id_time
                        )

                        print("Equipe excluída com sucesso!")

                    else:
                        print("Exclusão cancelada.")

                elif opcao == "0":
                    return

                else:
                    print("Opção inválida.")

            except (ValueError, OSError) as erro:
                print(f"Erro: {erro}")

    # =========================================================
    # RF02 - GERENCIAR CAMPEONATOS
    # =========================================================

    def exibir_campeonatos(self):
        campeonatos = (
            self.gerenciador_campeonatos.listar_campeonatos()
        )

        if not campeonatos:
            print("Nenhum campeonato cadastrado.")
            return

        print(
            f"\n{'ID':<5}{'Campeonato':<30}"
            f"{'Ano':<8}{'Equipes':<10}"
        )

        print("-" * 53)

        for campeonato in campeonatos:
            print(
                f"{campeonato.id_campeonato:<5}"
                f"{campeonato.nome:<30}"
                f"{campeonato.temporada:<8}"
                f"{len(campeonato.equipes):<10}"
            )

    def menu_campeonatos(self):
        while True:
            self.exibir_titulo("GERENCIAR CAMPEONATOS")

            print("1 - Criar campeonato")
            print("2 - Consultar campeonato")
            print("3 - Listar campeonatos")
            print("4 - Inscrever equipe")
            print("5 - Remover equipe inscrita")
            print("0 - Voltar")

            opcao = input("\nSelecione uma opção: ").strip()

            try:
                if opcao == "1":
                    nome = input("Nome do campeonato: ")

                    temporada = self.ler_inteiro(
                        "Temporada: "
                    )

                    print("\n1 - Turno único")
                    print("2 - Turno e returno")

                    escolha = input("Formato: ").strip()

                    formatos = {
                        "1": "TURNO_UNICO",
                        "2": "TURNO_E_RETURNO"
                    }

                    if escolha not in formatos:
                        raise ValueError("Formato inválido.")

                    vagas_classificacao = self.ler_inteiro(
                        "Vagas de classificação: "
                    )

                    vagas_rebaixamento = self.ler_inteiro(
                        "Vagas de rebaixamento: "
                    )

                    campeonato = (
                        self.gerenciador_campeonatos
                        .criar_campeonato(
                            nome,
                            temporada,
                            formatos[escolha],
                            vagas_classificacao,
                            vagas_rebaixamento
                        )
                    )

                    print(
                        f"Campeonato criado com sucesso! "
                        f"ID: {campeonato.id_campeonato}"
                    )

                elif opcao == "2":
                    id_campeonato = self.selecionar_campeonato()

                    campeonato = (
                        self.gerenciador_campeonatos
                        .consultar_campeonato(id_campeonato)
                    )

                    print(f"\nNome: {campeonato.nome}")
                    print(f"Temporada: {campeonato.temporada}")
                    print(f"Formato: {campeonato.formato}")

                    print(
                        "Vagas de classificação: "
                        f"{campeonato.vagas_classificacao}"
                    )

                    print(
                        "Vagas de rebaixamento: "
                        f"{campeonato.vagas_rebaixamento}"
                    )

                    print("\nEquipes inscritas:")

                    if not campeonato.equipes:
                        print("Nenhuma equipe inscrita.")

                    for id_time in campeonato.equipes:
                        nome = self.obter_nome_equipe(id_time)
                        print(f"{id_time} - {nome}")

                elif opcao == "3":
                    self.exibir_campeonatos()

                elif opcao == "4":
                    id_campeonato = self.selecionar_campeonato()

                    self.exibir_equipes()

                    id_time = self.ler_inteiro(
                        "ID da equipe: "
                    )

                    self.gerenciador_campeonatos.inscrever_equipe(
                        id_campeonato, id_time
                    )

                    print("Equipe inscrita com sucesso!")

                elif opcao == "5":
                    id_campeonato = self.selecionar_campeonato()

                    campeonato = (
                        self.gerenciador_campeonatos
                        .consultar_campeonato(id_campeonato)
                    )

                    for id_time in campeonato.equipes:
                        print(
                            f"{id_time} - "
                            f"{self.obter_nome_equipe(id_time)}"
                        )

                    id_time = self.ler_inteiro(
                        "ID da equipe a remover: "
                    )

                    self.gerenciador_campeonatos.remover_equipe(
                        id_campeonato, id_time
                    )

                    print("Equipe removida com sucesso!")

                elif opcao == "0":
                    return

                else:
                    print("Opção inválida.")

            except (ValueError, OSError) as erro:
                print(f"Erro: {erro}")

    # =========================================================
    # RF03 - GERENCIAR TABELA DE PARTIDAS
    # =========================================================

    def exibir_partidas(self, partidas):
        if not partidas:
            print("Nenhuma partida encontrada.")
            return

        partidas = sorted(
            partidas,
            key=lambda partida: partida.rodada
        )

        rodada_atual = None

        for partida in partidas:

            if partida.rodada != rodada_atual:
                rodada_atual = partida.rodada

                print(f"\nRODADA {rodada_atual}")
                print("-" * 65)

            mandante = self.obter_nome_equipe(
                partida.id_mandante
            )

            visitante = self.obter_nome_equipe(
                partida.id_visitante
            )

            if partida.realizada:
                placar = (
                    f"{partida.gols_mandante} x "
                    f"{partida.gols_visitante}"
                )

            else:
                placar = "- x -"

            print(
                f"[ID {partida.id_partida:03}] "
                f"{mandante:<20} "
                f"{placar:^9} "
                f"{visitante}"
            )

    def menu_partidas(self):
        while True:
            self.exibir_titulo("TABELA DE PARTIDAS")

            print("1 - Gerar tabela de partidas")
            print("2 - Listar todas as partidas")
            print("3 - Consultar partidas por rodada")
            print("0 - Voltar")

            opcao = input("\nSelecione uma opção: ").strip()

            try:
                if opcao == "1":
                    id_campeonato = self.selecionar_campeonato()

                    partidas = (
                        self.gerenciador_partidas
                        .gerar_tabela(id_campeonato)
                    )

                    print("Tabela gerada com sucesso!")
                    print(f"Total de partidas: {len(partidas)}")

                    total_rodadas = len({
                        partida.rodada for partida in partidas
                    })

                    print(f"Total de rodadas: {total_rodadas}")

                    self.exibir_partidas(partidas)

                elif opcao == "2":
                    id_campeonato = self.selecionar_campeonato()

                    partidas = (
                        self.gerenciador_partidas
                        .listar_partidas(id_campeonato)
                    )

                    self.exibir_partidas(partidas)

                elif opcao == "3":
                    id_campeonato = self.selecionar_campeonato()

                    rodada = self.ler_inteiro(
                        "Número da rodada: "
                    )

                    partidas = (
                        self.gerenciador_partidas
                        .listar_rodada(id_campeonato, rodada)
                    )

                    self.exibir_partidas(partidas)

                elif opcao == "0":
                    return

                else:
                    print("Opção inválida.")

            except (ValueError, OSError) as erro:
                print(f"Erro: {erro}")

    # =========================================================
    # RF04 - GERENCIAR RESULTADOS
    # =========================================================

    def menu_resultados(self):
        while True:
            self.exibir_titulo("GERENCIAR RESULTADOS")

            print("1 - Registrar resultado")
            print("2 - Corrigir resultado")
            print("3 - Listar partidas realizadas")
            print("4 - Listar partidas pendentes")
            print("0 - Voltar")

            opcao = input("\nSelecione uma opção: ").strip()

            try:
                if opcao in ("1", "2"):
                    id_campeonato = self.selecionar_campeonato()

                    if opcao == "1":
                        partidas = (
                            self.gerenciador_partidas
                            .listar_partidas_pendentes(
                                id_campeonato
                            )
                        )

                    else:
                        partidas = (
                            self.gerenciador_partidas
                            .listar_partidas_realizadas(
                                id_campeonato
                            )
                        )

                    self.exibir_partidas(partidas)

                    if not partidas:
                        continue

                    id_partida = self.ler_inteiro(
                        "\nID da partida: "
                    )

                    partidas_por_id = {
                        partida.id_partida: partida
                        for partida in partidas
                    }

                    if id_partida not in partidas_por_id:
                        raise ValueError(
                            "Partida indisponível para esta operação."
                        )

                    partida = partidas_por_id[id_partida]

                    print(
                        f"\n{self.obter_nome_equipe(partida.id_mandante)}"
                        " x "
                        f"{self.obter_nome_equipe(partida.id_visitante)}"
                    )

                    resultado = self.ler_resultado(partida)

                    if opcao == "1":
                        self.gerenciador_partidas.registrar_resultado(
                            id_partida, **resultado
                        )

                        print("Resultado registrado com sucesso!")

                    else:
                        self.gerenciador_partidas.corrigir_resultado(
                            id_partida, **resultado
                        )

                        print("Resultado corrigido com sucesso!")

                elif opcao == "3":
                    id_campeonato = self.selecionar_campeonato()

                    partidas = (
                        self.gerenciador_partidas
                        .listar_partidas_realizadas(id_campeonato)
                    )

                    self.exibir_partidas(partidas)

                elif opcao == "4":
                    id_campeonato = self.selecionar_campeonato()

                    partidas = (
                        self.gerenciador_partidas
                        .listar_partidas_pendentes(id_campeonato)
                    )

                    self.exibir_partidas(partidas)

                elif opcao == "0":
                    return

                else:
                    print("Opção inválida.")

            except (ValueError, OSError) as erro:
                print(f"Erro: {erro}")

    # =========================================================
    # RF05 - CONSULTAR CLASSIFICAÇÃO
    # =========================================================

    def exibir_classificacao(self, tabela):
        if not tabela:
            print("Nenhuma equipe na classificação.")
            return

        print()

        print(
            f"{'POS':<5}"
            f"{'EQUIPE':<24}"
            f"{'P':>4}"
            f"{'J':>4}"
            f"{'V':>4}"
            f"{'E':>4}"
            f"{'D':>4}"
            f"{'GP':>4}"
            f"{'GC':>4}"
            f"{'SG':>4}"
            f"{'CA':>4}"
            f"{'CV':>4}"
            f"{'AP%':>8}"
            f"  {'SITUAÇÃO'}"
        )

        print("-" * 115)

        for equipe in tabela:
            posicao = str(equipe.posicao)

            if equipe.empate_nao_resolvido:
                posicao += "*"

            print(
                f"{posicao:<5}"
                f"{equipe.nome_time:<24}"
                f"{equipe.pontos:>4}"
                f"{equipe.jogos:>4}"
                f"{equipe.vitorias:>4}"
                f"{equipe.empates:>4}"
                f"{equipe.derrotas:>4}"
                f"{equipe.gols_pro:>4}"
                f"{equipe.gols_contra:>4}"
                f"{equipe.saldo_gols:>4}"
                f"{equipe.cartoes_amarelos:>4}"
                f"{equipe.cartoes_vermelhos:>4}"
                f"{equipe.aproveitamento:>8.2f}"
                f"  {equipe.situacao}"
            )

        print("\nLegenda:")
        print("P: Pontos | J: Jogos | V: Vitórias")
        print("E: Empates | D: Derrotas")
        print("GP: Gols pró | GC: Gols contra | SG: Saldo")
        print("CA: Cartões amarelos | CV: Cartões vermelhos")
        print("AP%: Aproveitamento")
        print("*: Empate não resolvido pelos critérios disponíveis")

    def menu_classificacao(self):
        self.exibir_titulo("CLASSIFICAÇÃO DO CAMPEONATO")

        id_campeonato = self.selecionar_campeonato()

        tabela = self.classificacao.gerar_classificacao(
            id_campeonato
        )

        self.exibir_classificacao(tabela)

    # =========================================================
    # RF06 - SIMULAR RESULTADOS
    # =========================================================

    def menu_simulacao(self):
        self.exibir_titulo("SIMULAÇÃO DE RESULTADOS")

        id_campeonato = self.selecionar_campeonato()

        partidas = self.gerenciador_partidas.listar_partidas(
            id_campeonato
        )

        if not partidas:
            raise ValueError(
                "O campeonato ainda não possui partidas."
            )

        partidas_por_id = {
            partida.id_partida: partida
            for partida in partidas
        }

        resultados = {}

        self.exibir_partidas(partidas)

        while True:
            print("\nInforme uma partida para simular.")
            print("Digite 0 para finalizar a simulação.")
            print("Digite -1 para cancelar.")

            id_partida = self.ler_inteiro("ID da partida: ")

            if id_partida == -1:
                print("Simulação cancelada.")
                return

            if id_partida == 0:
                break

            if id_partida not in partidas_por_id:
                print("Partida não encontrada no campeonato.")
                continue

            partida = partidas_por_id[id_partida]

            print(
                f"\n{self.obter_nome_equipe(partida.id_mandante)}"
                " x "
                f"{self.obter_nome_equipe(partida.id_visitante)}"
            )

            resultado = self.ler_resultado(partida)
            resultado["id_partida"] = id_partida

            resultados[id_partida] = resultado

            print("Resultado hipotético adicionado.")

        if not resultados:
            print("Nenhum resultado foi informado.")
            return

        lista_resultados = list(resultados.values())

        tabela_simulada = self.simulador.simular_resultados(
            id_campeonato,
            lista_resultados
        )

        self.exibir_titulo("CLASSIFICAÇÃO SIMULADA")

        self.exibir_classificacao(tabela_simulada)

        comparacao = self.simulador.comparar_classificacoes(
            id_campeonato,
            lista_resultados
        )

        self.exibir_titulo("COMPARAÇÃO DAS CLASSIFICAÇÕES")

        print(
            f"{'EQUIPE':<24}"
            f"{'POS.OF':>8}"
            f"{'POS.SIM':>9}"
            f"{'VAR.POS':>9}"
            f"{'PTS.OF':>8}"
            f"{'PTS.SIM':>9}"
            f"{'VAR.PTS':>9}"
        )

        print("-" * 76)

        for equipe in comparacao:
            print(
                f"{equipe['nome_time']:<24}"
                f"{equipe['posicao_oficial']:>8}"
                f"{equipe['posicao_simulada']:>9}"
                f"{equipe['variacao_posicao']:>+9}"
                f"{equipe['pontos_oficiais']:>8}"
                f"{equipe['pontos_simulados']:>9}"
                f"{equipe['variacao_pontos']:>+9}"
            )

            if (
                equipe["situacao_oficial"]
                != equipe["situacao_simulada"]
            ):
                print(
                    f"  Situação: {equipe['situacao_oficial']}"
                    f" -> {equipe['situacao_simulada']}"
                )

        print("\nSimulação concluída.")
        print("Os resultados oficiais não foram alterados.")

    # =========================================================
    # RF07 - IMPORTAR RESULTADOS
    # =========================================================

    def menu_importacao(self):
        self.exibir_titulo("IMPORTAR RESULTADOS")

        id_campeonato = self.selecionar_campeonato()

        confirmacao = input(
            "\nConfirma a importação dos resultados? (S/N): "
        ).strip().upper()

        if confirmacao != "S":
            print("Importação cancelada.")
            return

        print("\nConsultando API de resultados...")

        resultado = self.importador.importar_resultados(
            id_campeonato
        )

        print("\nImportação concluída com sucesso!")

        print(
            f"Resultados recebidos: {resultado['recebidos']}"
        )

        print(
            f"Resultados importados: {resultado['importados']}"
        )

        print(
            f"Resultados ignorados: {resultado['ignorados']}"
        )

    # =========================================================
    # MENU PRINCIPAL
    # =========================================================

    def executar(self):
        opcoes = {
            "1": self.menu_equipes,
            "2": self.menu_campeonatos,
            "3": self.menu_partidas,
            "4": self.menu_resultados,
            "5": self.menu_classificacao,
            "6": self.menu_simulacao,
            "7": self.menu_importacao
        }

        while True:
            self.exibir_titulo("LIGAMANAGER")

            print("Sistema de Gestão de Campeonatos\n")

            print("1 - Gerenciar equipes")
            print("2 - Gerenciar campeonatos")
            print("3 - Gerenciar tabela de partidas")
            print("4 - Gerenciar resultados")
            print("5 - Consultar classificação")
            print("6 - Simular resultados")
            print("7 - Importar resultados")
            print("0 - Sair")

            opcao = input("\nSelecione uma opção: ").strip()

            if opcao == "0":
                print("\nLigaManager encerrado.")
                break

            if opcao not in opcoes:
                print("Opção inválida.")
                continue

            try:
                opcoes[opcao]()

            except ConnectionError as erro:
                print(f"\nFalha na comunicação com a API: {erro}")

            except (ValueError, OSError, KeyError) as erro:
                print(f"\nErro: {erro}")


# =============================================================
# INICIALIZAÇÃO DO SISTEMA
# =============================================================

if __name__ == "__main__":
    try:
        sistema = LigaManager()
        sistema.executar()

    except (KeyboardInterrupt, EOFError):
        print("\nSistema encerrado pelo usuário.")

    except (ValueError, OSError, KeyError) as erro:
        print(f"\nErro na inicialização: {erro}")