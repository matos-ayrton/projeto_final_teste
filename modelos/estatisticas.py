class Estatisticas:

    def __init__(self, id_time, nome_time):
        self.id_time = id_time
        self.nome_time = nome_time

        self.pontos = 0
        self.jogos = 0
        self.vitorias = 0
        self.empates = 0
        self.derrotas = 0

        self.gols_pro = 0
        self.gols_contra = 0

        self.cartoes_amarelos = 0
        self.cartoes_vermelhos = 0

        self.posicao = 0
        self.situacao = "NEUTRA"
        self.empate_nao_resolvido = False

    @property
    def saldo_gols(self):
        return self.gols_pro - self.gols_contra

    @property
    def aproveitamento(self):
        if self.jogos == 0:
            return 0.0

        return round(
            (self.pontos / (self.jogos * 3)) * 100,
            2
        )

    def contabilizar_partida(self, partida):
        if not partida.realizada:
            raise ValueError("A partida ainda não foi realizada.")

        if self.id_time == partida.id_mandante:
            gols_pro = partida.gols_mandante
            gols_contra = partida.gols_visitante

            amarelos = partida.amarelos_mandante
            vermelhos = partida.vermelhos_mandante

        elif self.id_time == partida.id_visitante:
            gols_pro = partida.gols_visitante
            gols_contra = partida.gols_mandante

            amarelos = partida.amarelos_visitante
            vermelhos = partida.vermelhos_visitante

        else:
            raise ValueError("A equipe não participa desta partida.")

        self.jogos += 1

        self.gols_pro += gols_pro
        self.gols_contra += gols_contra

        self.cartoes_amarelos += amarelos
        self.cartoes_vermelhos += vermelhos

        if gols_pro > gols_contra:
            self.vitorias += 1
            self.pontos += 3

        elif gols_pro == gols_contra:
            self.empates += 1
            self.pontos += 1

        else:
            self.derrotas += 1

    def to_dict(self):
        return {
            "posicao": self.posicao,
            "id_time": self.id_time,
            "nome_time": self.nome_time,
            "pontos": self.pontos,
            "jogos": self.jogos,
            "vitorias": self.vitorias,
            "empates": self.empates,
            "derrotas": self.derrotas,
            "gols_pro": self.gols_pro,
            "gols_contra": self.gols_contra,
            "saldo_gols": self.saldo_gols,
            "aproveitamento": self.aproveitamento,
            "cartoes_amarelos": self.cartoes_amarelos,
            "cartoes_vermelhos": self.cartoes_vermelhos,
            "situacao": self.situacao,
            "empate_nao_resolvido": self.empate_nao_resolvido
        }