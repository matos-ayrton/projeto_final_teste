from modelos.partida import Partida
from repositorios.repositorio_json import RepositorioJSON
from servicos.gerenciador_campeonatos import GerenciadorCampeonatos


class GerenciadorPartidas:

    def __init__(
        self,
        caminho_arquivo="dados/partidas.json",
        gerenciador_campeonatos=None
    ):
        self.repositorio = RepositorioJSON(caminho_arquivo)

        self.gerenciador_campeonatos = (
            gerenciador_campeonatos
            if gerenciador_campeonatos is not None
            else GerenciadorCampeonatos()
        )

        self.partidas = self.carregar_partidas()

    def carregar_partidas(self):
        dados = self.repositorio.carregar_dados()

        return [
            Partida.from_dict(dado)
            for dado in dados
        ]

    def salvar_partidas(self):
        dados = [
            partida.to_dict()
            for partida in self.partidas
        ]

        self.repositorio.salvar_dados(dados)

    def gerar_id(self):
        if not self.partidas:
            return 1

        return max(
            partida.id_partida
            for partida in self.partidas
        ) + 1

    def consultar_partida(self, id_partida):
        for partida in self.partidas:
            if partida.id_partida == id_partida:
                return partida

        return None

    def listar_partidas(self, id_campeonato):
        return [
            partida for partida in self.partidas
            if partida.id_campeonato == id_campeonato
        ]

    def listar_rodada(self, id_campeonato, rodada):
        return [
            partida for partida in self.partidas
            if partida.id_campeonato == id_campeonato
            and partida.rodada == rodada
        ]

    def gerar_tabela(self, id_campeonato):
        campeonato = (
            self.gerenciador_campeonatos
            .consultar_campeonato(id_campeonato)
        )

        if campeonato is None:
            raise ValueError("Campeonato não encontrado.")

        if self.listar_partidas(id_campeonato):
            raise ValueError("Campeonato já possui partidas.")

        equipes = campeonato.equipes.copy()

        for id_time in equipes:
            equipe = (
                self.gerenciador_campeonatos
                .gerenciador_equipes
                .consultar_equipe(id_time)
            )

            if equipe is None:
                raise ValueError(
                    f"Equipe de ID {id_time} não encontrada."
                )

        if len(equipes) < 2:
            raise ValueError(
                "O campeonato precisa de pelo menos duas equipes."
            )

        if (
            campeonato.vagas_classificacao
            + campeonato.vagas_rebaixamento
            > len(equipes)
        ):
            raise ValueError(
                "Quantidade de vagas superior ao total de equipes."
            )

        if len(equipes) % 2 != 0:
            equipes.append(None)

        quantidade = len(equipes)
        total_rodadas = quantidade - 1

        novas_partidas = []
        proximo_id = self.gerar_id()

        # Geração do primeiro turno
        for rodada in range(total_rodadas):

            for i in range(quantidade // 2):
                mandante = equipes[i]
                visitante = equipes[quantidade - 1 - i]

                if mandante is None or visitante is None:
                    continue

                # Alternância do mando de campo
                if rodada % 2 != 0:
                    mandante, visitante = visitante, mandante

                partida = Partida(
                    proximo_id,
                    id_campeonato,
                    rodada + 1,
                    mandante,
                    visitante
                )

                novas_partidas.append(partida)
                proximo_id += 1

            # Mantém a primeira equipe fixa e rotaciona as demais
            equipes = (
                [equipes[0]]
                + [equipes[-1]]
                + equipes[1:-1]
            )

        # Geração do returno
        if campeonato.formato == "TURNO_E_RETURNO":

            partidas_turno = novas_partidas.copy()

            for partida in partidas_turno:

                partida_returno = Partida(
                    proximo_id,
                    id_campeonato,
                    partida.rodada + total_rodadas,
                    partida.id_visitante,
                    partida.id_mandante
                )

                novas_partidas.append(partida_returno)
                proximo_id += 1

        self.partidas.extend(novas_partidas)
        self.salvar_partidas()

        return novas_partidas

    def registrar_resultado(
        self, id_partida,
        gols_mandante, gols_visitante,
        amarelos_mandante=0, amarelos_visitante=0,
        vermelhos_mandante=0, vermelhos_visitante=0
    ):
        partida = self.consultar_partida(id_partida)

        if partida is None:
            raise ValueError("Partida não encontrada.")

        partida.registrar_resultado(
            gols_mandante,
            gols_visitante,
            amarelos_mandante,
            amarelos_visitante,
            vermelhos_mandante,
            vermelhos_visitante
        )

        self.salvar_partidas()

        return partida

    def corrigir_resultado(
        self, id_partida,
        gols_mandante, gols_visitante,
        amarelos_mandante=0, amarelos_visitante=0,
        vermelhos_mandante=0, vermelhos_visitante=0
    ):
        partida = self.consultar_partida(id_partida)

        if partida is None:
            raise ValueError("Partida não encontrada.")

        partida.corrigir_resultado(
            gols_mandante,
            gols_visitante,
            amarelos_mandante,
            amarelos_visitante,
            vermelhos_mandante,
            vermelhos_visitante
        )

        self.salvar_partidas()

        return partida

    def listar_partidas_realizadas(self, id_campeonato):
        return [
            partida
            for partida in self.listar_partidas(id_campeonato)
            if partida.realizada
        ]

    def listar_partidas_pendentes(self, id_campeonato):
        return [
            partida
            for partida in self.listar_partidas(id_campeonato)
            if not partida.realizada
        ]