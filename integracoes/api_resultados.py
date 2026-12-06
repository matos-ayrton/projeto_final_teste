from repositorios.repositorio_json import RepositorioJSON


class APIResultados:

    def __init__(
        self,
        caminho_arquivo="dados/resultados_externos.json"
    ):
        self.repositorio = RepositorioJSON(caminho_arquivo)

    def consultar_resultados(self, id_campeonato):
        resultados = self.repositorio.carregar_dados()

        return [
            resultado
            for resultado in resultados
            if resultado["id_campeonato"] == id_campeonato
        ]