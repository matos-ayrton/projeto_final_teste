from modelos.campeonato import Campeonato
from repositorios.repositorio_json import RepositorioJSON
from servicos.gerenciador_equipes import GerenciadorEquipes


class GerenciadorCampeonatos:

    def __init__(
        self,
        caminho_arquivo="dados/campeonatos.json",
        gerenciador_equipes=None,
        caminho_partidas="dados/partidas.json"
    ):
        self.repositorio = RepositorioJSON(caminho_arquivo)

        self.repositorio_partidas = RepositorioJSON(
            caminho_partidas
        )

        self.gerenciador_equipes = (
            gerenciador_equipes
            if gerenciador_equipes is not None
            else GerenciadorEquipes(
                caminho_campeonatos=caminho_arquivo
            )
        )

        self.campeonatos = self.carregar_campeonatos()

    def possui_partidas(self, id_campeonato):
        partidas = self.repositorio_partidas.carregar_dados()

        return any(
            partida["id_campeonato"] == id_campeonato
            for partida in partidas
        )

    def carregar_campeonatos(self):
        dados = self.repositorio.carregar_dados()

        return [
            Campeonato.from_dict(dado)
            for dado in dados
        ]

    def salvar_campeonatos(self):
        dados = [
            campeonato.to_dict()
            for campeonato in self.campeonatos
        ]

        self.repositorio.salvar_dados(dados)

    def gerar_id(self):
        if not self.campeonatos:
            return 1

        return max(
            campeonato.id_campeonato
            for campeonato in self.campeonatos
        ) + 1

    def criar_campeonato(
        self, nome, temporada, formato,
        vagas_classificacao=0, vagas_rebaixamento=0
    ):
        campeonato = Campeonato(
            self.gerar_id(),
            nome,
            temporada,
            formato,
            vagas_classificacao,
            vagas_rebaixamento
        )

        self.campeonatos.append(campeonato)
        self.salvar_campeonatos()

        return campeonato

    def consultar_campeonato(self, id_campeonato):
        for campeonato in self.campeonatos:
            if campeonato.id_campeonato == id_campeonato:
                return campeonato

        return None

    def listar_campeonatos(self):
        return self.campeonatos.copy()

    def inscrever_equipe(self, id_campeonato, id_time):
        campeonato = self.consultar_campeonato(
            id_campeonato
        )

        if campeonato is None:
            raise ValueError("Campeonato não encontrado.")

        if self.possui_partidas(id_campeonato):
            raise ValueError(
                "Não é possível inscrever equipes após "
                "a geração das partidas."
            )

        equipe = self.gerenciador_equipes.consultar_equipe(
            id_time
        )

        if equipe is None:
            raise ValueError("Equipe não cadastrada.")

        campeonato.inscrever_equipe(id_time)

        self.salvar_campeonatos()

    def remover_equipe(self, id_campeonato, id_time):
        campeonato = self.consultar_campeonato(
            id_campeonato
        )

        if campeonato is None:
            raise ValueError("Campeonato não encontrado.")

        if self.possui_partidas(id_campeonato):
            raise ValueError(
                "Não é possível remover equipes após "
                "a geração das partidas."
            )

        campeonato.remover_equipe(id_time)

        self.salvar_campeonatos()