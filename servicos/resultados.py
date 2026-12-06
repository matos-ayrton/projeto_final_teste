from copy import deepcopy
from integracoes.api_resultados import APIResultados


class ImportadorResultados:

    def __init__(
        self,
        gerenciador_partidas,
        gerenciador_campeonatos,
        api_resultados=None
    ):
        self.gerenciador_partidas = gerenciador_partidas
        self.gerenciador_campeonatos = gerenciador_campeonatos

        self.api_resultados = (
            api_resultados
            if api_resultados is not None
            else APIResultados()
        )

    def _extrair_dados_resultado(self, resultado):
        campos_obrigatorios = [
            "id_campeonato",
            "id_partida",
            "gols_mandante",
            "gols_visitante"
        ]

        for campo in campos_obrigatorios:
            if campo not in resultado:
                raise ValueError(
                    f"Campo obrigatório ausente: {campo}."
                )

        dados = {
            "gols_mandante": resultado["gols_mandante"],
            "gols_visitante": resultado["gols_visitante"],

            "amarelos_mandante": resultado.get(
                "amarelos_mandante", 0
            ),

            "amarelos_visitante": resultado.get(
                "amarelos_visitante", 0
            ),

            "vermelhos_mandante": resultado.get(
                "vermelhos_mandante", 0
            ),

            "vermelhos_visitante": resultado.get(
                "vermelhos_visitante", 0
            )
        }

        for campo, valor in dados.items():
            if type(valor) is not int or valor < 0:
                raise ValueError(
                    f"Valor inválido para o campo {campo}."
                )

        return dados

    def importar_resultados(self, id_campeonato):
        campeonato = (
            self.gerenciador_campeonatos
            .consultar_campeonato(id_campeonato)
        )

        if campeonato is None:
            raise ValueError("Campeonato não encontrado.")

        resultados = self.api_resultados.consultar_resultados(
            id_campeonato
        )

        if not isinstance(resultados, list):
            raise ValueError("Resposta inválida da API.")

        partidas_copiadas = deepcopy(
            self.gerenciador_partidas.partidas
        )

        partidas_por_id = {
            partida.id_partida: partida
            for partida in partidas_copiadas
            if partida.id_campeonato == id_campeonato
        }

        ids_processados = set()

        importados = 0
        ignorados = 0

        for resultado in resultados:

            if not isinstance(resultado, dict):
                raise ValueError("Resultado externo inválido.")

            dados = self._extrair_dados_resultado(resultado)

            id_externo = resultado["id_campeonato"]

            if type(id_externo) is not int or id_externo <= 0:
                raise ValueError("ID de campeonato inválido.")

            if id_externo != id_campeonato:
                raise ValueError(
                    "Resultado pertence a outro campeonato."
                )

            id_partida = resultado["id_partida"]

            if type(id_partida) is not int or id_partida <= 0:
                raise ValueError("ID de partida inválido.")

            if id_partida in ids_processados:
                raise ValueError(
                    "Resultado duplicado na resposta da API."
                )

            if id_partida not in partidas_por_id:
                raise ValueError(
                    "Partida não encontrada no campeonato."
                )

            partida = partidas_por_id[id_partida]

            ids_processados.add(id_partida)

            if partida.realizada:

                dados_atuais = {
                    campo: getattr(partida, campo)
                    for campo in dados
                }

                if dados_atuais == dados:
                    ignorados += 1
                    continue

                raise ValueError(
                    "Resultado externo diverge do resultado oficial."
                )

            partida.registrar_resultado(**dados)

            importados += 1

        if importados > 0:

            dados = [
                partida.to_dict()
                for partida in partidas_copiadas
            ]

            self.gerenciador_partidas.repositorio.salvar_dados(
                dados
            )

            self.gerenciador_partidas.partidas = partidas_copiadas

        return {
            "status": "sucesso",
            "recebidos": len(resultados),
            "importados": importados,
            "ignorados": ignorados
        }