from modelos.equipe import Equipe
from repositorios.repositorio_json import RepositorioJSON


class GerenciadorEquipes:

    def __init__(
        self,
        caminho_arquivo="dados/equipes.json",
        caminho_campeonatos="dados/campeonatos.json"
    ):
        self.repositorio = RepositorioJSON(caminho_arquivo)

        self.repositorio_campeonatos = RepositorioJSON(
            caminho_campeonatos
        )

        self.equipes = self.carregar_equipes()

    def carregar_equipes(self):
        dados = self.repositorio.carregar_dados()

        return [Equipe.from_dict(dado) for dado in dados]

    def salvar_equipes(self):
        dados = [equipe.to_dict() for equipe in self.equipes]

        self.repositorio.salvar_dados(dados)

    def gerar_id(self):
        if not self.equipes:
            return 1

        return max(equipe.id_time for equipe in self.equipes) + 1

    def cadastrar_equipe(self, nome, sigla, estado):
        id_time = self.gerar_id()

        equipe = Equipe(id_time, nome, sigla, estado)

        self.equipes.append(equipe)
        self.salvar_equipes()

        return equipe

    def consultar_equipe(self, id_time):
        for equipe in self.equipes:
            if equipe.id_time == id_time:
                return equipe

        return None

    def listar_equipes(self):
        return self.equipes.copy()

    def atualizar_equipe(self, id_time, nome, sigla, estado):
        equipe = self.consultar_equipe(id_time)

        if equipe is None:
            raise ValueError("Equipe não encontrada.")

        equipe.atualizar_dados(nome, sigla, estado)
        self.salvar_equipes()

        return equipe

    def excluir_equipe(self, id_time):
        equipe = self.consultar_equipe(id_time)

        if equipe is None:
            raise ValueError("Equipe não encontrada.")

        if self.verificar_vinculo_campeonato(id_time):
            raise ValueError(
                "Não é possível excluir uma equipe "
                "inscrita em um campeonato."
            )

        self.equipes.remove(equipe)
        self.salvar_equipes()

    def verificar_vinculo_campeonato(self, id_time):
        campeonatos = (
            self.repositorio_campeonatos.carregar_dados()
        )

        for campeonato in campeonatos:
            if id_time in campeonato["equipes"]:
                return True

        return False