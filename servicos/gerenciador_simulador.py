from copy import deepcopy


class Simulador:

    def __init__(self, gerenciador_partidas, classificacao):
        self.gerenciador_partidas = gerenciador_partidas
        self.classificacao = classificacao

    def simular_resultados(self, id_campeonato, resultados):
        partidas_oficiais = (
            self.gerenciador_partidas
            .listar_partidas(id_campeonato)
        )

        partidas_simuladas = deepcopy(partidas_oficiais)

        partidas_por_id = {
            partida.id_partida: partida
            for partida in partidas_simuladas
        }

        ids_simulados = set()

        for resultado in resultados:

            id_partida = resultado["id_partida"]

            if id_partida not in partidas_por_id:
                raise ValueError(
                    "Partida não pertence ao campeonato."
                )

            if id_partida in ids_simulados:
                raise ValueError(
                    "Resultado hipotético duplicado."
                )

            partida = partidas_por_id[id_partida]

            gols_mandante = resultado["gols_mandante"]
            gols_visitante = resultado["gols_visitante"]

            amarelos_mandante = resultado.get(
                "amarelos_mandante",
                partida.amarelos_mandante
            )

            amarelos_visitante = resultado.get(
                "amarelos_visitante",
                partida.amarelos_visitante
            )

            vermelhos_mandante = resultado.get(
                "vermelhos_mandante",
                partida.vermelhos_mandante
            )

            vermelhos_visitante = resultado.get(
                "vermelhos_visitante",
                partida.vermelhos_visitante
            )

            if partida.realizada:
                partida.corrigir_resultado(
                    gols_mandante,
                    gols_visitante,
                    amarelos_mandante,
                    amarelos_visitante,
                    vermelhos_mandante,
                    vermelhos_visitante
                )

            else:
                partida.registrar_resultado(
                    gols_mandante,
                    gols_visitante,
                    amarelos_mandante,
                    amarelos_visitante,
                    vermelhos_mandante,
                    vermelhos_visitante
                )

            ids_simulados.add(id_partida)

        return self.classificacao.calcular_classificacao(
            id_campeonato,
            partidas_simuladas
        )

    def comparar_classificacoes(
        self, id_campeonato, resultados
    ):
        tabela_oficial = (
            self.classificacao
            .gerar_classificacao(id_campeonato)
        )

        tabela_simulada = self.simular_resultados(
            id_campeonato,
            resultados
        )

        oficiais_por_id = {
            equipe.id_time: equipe
            for equipe in tabela_oficial
        }

        comparacao = []

        for simulada in tabela_simulada:

            oficial = oficiais_por_id[simulada.id_time]

            comparacao.append({
                "id_time": simulada.id_time,
                "nome_time": simulada.nome_time,

                "posicao_oficial": oficial.posicao,
                "posicao_simulada": simulada.posicao,

                "variacao_posicao": (
                    oficial.posicao - simulada.posicao
                ),

                "pontos_oficiais": oficial.pontos,
                "pontos_simulados": simulada.pontos,

                "variacao_pontos": (
                    simulada.pontos - oficial.pontos
                ),

                "situacao_oficial": oficial.situacao,
                "situacao_simulada": simulada.situacao
            })

        return comparacao