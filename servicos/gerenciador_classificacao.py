from itertools import groupby
from modelos.estatisticas import Estatisticas


class Classificacao:

    def __init__(
        self,
        gerenciador_equipes,
        gerenciador_campeonatos,
        gerenciador_partidas
    ):
        self.gerenciador_equipes = gerenciador_equipes
        self.gerenciador_campeonatos = gerenciador_campeonatos
        self.gerenciador_partidas = gerenciador_partidas

    def gerar_classificacao(self, id_campeonato):
        partidas = self.gerenciador_partidas.listar_partidas(
            id_campeonato
        )

        return self.calcular_classificacao(
            id_campeonato, partidas
        )

    def calcular_classificacao(self, id_campeonato, partidas):
        campeonato = (
            self.gerenciador_campeonatos
            .consultar_campeonato(id_campeonato)
        )

        if campeonato is None:
            raise ValueError("Campeonato não encontrado.")

        estatisticas = {}

        for id_time in campeonato.equipes:
            equipe = (
                self.gerenciador_equipes
                .consultar_equipe(id_time)
            )

            if equipe is None:
                raise ValueError("Equipe inscrita não encontrada.")

            estatisticas[id_time] = Estatisticas(
                equipe.id_time,
                equipe.nome_time
            )

        partidas_realizadas = []
        ids_contabilizados = set()

        for partida in partidas:

            if partida.id_campeonato != id_campeonato:
                raise ValueError(
                    "Partida pertence a outro campeonato."
                )

            if (
                partida.id_mandante not in estatisticas
                or partida.id_visitante not in estatisticas
            ):
                raise ValueError(
                    "Partida contém equipe não inscrita."
                )

            if not partida.realizada:
                continue

            if partida.id_partida in ids_contabilizados:
                raise ValueError("Resultado duplicado.")

            estatisticas[
                partida.id_mandante
            ].contabilizar_partida(partida)

            estatisticas[
                partida.id_visitante
            ].contabilizar_partida(partida)

            ids_contabilizados.add(partida.id_partida)
            partidas_realizadas.append(partida)

        tabela = self._ordenar_equipes(
            list(estatisticas.values()),
            partidas_realizadas
        )

        self._definir_posicoes(tabela, campeonato)

        return tabela

    def _criterios_principais(self, equipe):
        return (
            equipe.pontos,
            equipe.vitorias,
            equipe.saldo_gols,
            equipe.gols_pro
        )

    def _criterios_disciplinares(self, equipe):
        return (
            equipe.cartoes_vermelhos,
            equipe.cartoes_amarelos
        )

    def _confronto_direto(self, equipe_a, equipe_b, partidas):
        pontos_a = 0
        pontos_b = 0

        saldo_a = 0
        saldo_b = 0

        for partida in partidas:

            if {
                partida.id_mandante,
                partida.id_visitante
            } != {
                equipe_a.id_time,
                equipe_b.id_time
            }:
                continue

            if partida.id_mandante == equipe_a.id_time:
                gols_a = partida.gols_mandante
                gols_b = partida.gols_visitante
            else:
                gols_a = partida.gols_visitante
                gols_b = partida.gols_mandante

            saldo_a += gols_a - gols_b
            saldo_b += gols_b - gols_a

            if gols_a > gols_b:
                pontos_a += 3

            elif gols_b > gols_a:
                pontos_b += 3

            else:
                pontos_a += 1
                pontos_b += 1

        criterio_a = (pontos_a, saldo_a)
        criterio_b = (pontos_b, saldo_b)

        if criterio_a > criterio_b:
            return [equipe_a, equipe_b]

        if criterio_b > criterio_a:
            return [equipe_b, equipe_a]

        return None

    def _ordenar_equipes(self, equipes, partidas):
        equipes = sorted(
            equipes,
            key=self._criterios_principais,
            reverse=True
        )

        tabela = []

        for _, grupo in groupby(
            equipes,
            key=self._criterios_principais
        ):
            empatadas = list(grupo)

            if len(empatadas) == 1:
                tabela.extend(empatadas)
                continue

            if len(empatadas) == 2:
                confronto = self._confronto_direto(
                    empatadas[0],
                    empatadas[1],
                    partidas
                )

                if confronto is not None:
                    tabela.extend(confronto)
                    continue

            empatadas.sort(
                key=self._criterios_disciplinares
            )

            for _, subgrupo in groupby(
                empatadas,
                key=self._criterios_disciplinares
            ):
                iguais = list(subgrupo)

                if len(iguais) > 1:
                    for equipe in iguais:
                        equipe.empate_nao_resolvido = True

                tabela.extend(iguais)

        return tabela

    def _definir_posicoes(self, tabela, campeonato):
        total_equipes = len(tabela)

        if (
            campeonato.vagas_classificacao
            + campeonato.vagas_rebaixamento
            > total_equipes
        ):
            raise ValueError(
                "Quantidade de vagas incompatível "
                "com o total de equipes."
            )

        inicio_rebaixamento = (
            total_equipes
            - campeonato.vagas_rebaixamento
            + 1
        )

        i = 0

        while i < total_equipes:
            fim = i + 1

            if tabela[i].empate_nao_resolvido:
                while fim < total_equipes:
                    atual = tabela[fim]
                    anterior = tabela[i]

                    if (
                        not atual.empate_nao_resolvido
                        or self._criterios_principais(atual)
                        != self._criterios_principais(anterior)
                        or self._criterios_disciplinares(atual)
                        != self._criterios_disciplinares(anterior)
                    ):
                        break

                    fim += 1

            primeira_posicao = i + 1
            ultima_posicao = fim

            zonas = set()

            for posicao in range(
                primeira_posicao, ultima_posicao + 1
            ):
                if posicao <= campeonato.vagas_classificacao:
                    zonas.add("CLASSIFICACAO")

                elif posicao >= inicio_rebaixamento:
                    zonas.add("REBAIXAMENTO")

                else:
                    zonas.add("NEUTRA")

            situacao = (
                zonas.pop()
                if len(zonas) == 1
                else "INDEFINIDA"
            )

            for equipe in tabela[i:fim]:
                equipe.posicao = primeira_posicao
                equipe.situacao = situacao

            i = fim