import json
import os

class RepositorioJSON:

    def __init__(self, caminho_arquivo):
        self.caminho_arquivo = caminho_arquivo

    def carregar_dados(self):
        try:
            with open(
                self.caminho_arquivo, "r", encoding="utf-8"
            ) as arquivo:
                return json.load(arquivo)

        except FileNotFoundError:
            return []

    def salvar_dados(self, dados):
        caminho_temporario = (
            str(self.caminho_arquivo) + ".tmp"
        )

        try:
            with open(
                caminho_temporario, "w", encoding="utf-8"
            ) as arquivo:

                json.dump(
                    dados,
                    arquivo,
                    indent=4,
                    ensure_ascii=False
                )

            os.replace(
                caminho_temporario,
                self.caminho_arquivo
            )

        finally:
            if os.path.exists(caminho_temporario):
                os.remove(caminho_temporario)