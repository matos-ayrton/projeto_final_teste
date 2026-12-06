class Partida:

    def __init__(
        self, id_partida, id_campeonato, rodada,
        id_mandante, id_visitante,
        gols_mandante=None, gols_visitante=None,
        amarelos_mandante=0, amarelos_visitante=0,
        vermelhos_mandante=0, vermelhos_visitante=0,
        realizada=False
    ):
        self.id_partida = id_partida
        self.id_campeonato = id_campeonato
        self.rodada = rodada

        self.id_mandante = id_mandante
        self.id_visitante = id_visitante

        self.gols_mandante = gols_mandante
        self.gols_visitante = gols_visitante

        self.amarelos_mandante = amarelos_mandante
        self.amarelos_visitante = amarelos_visitante

        self.vermelhos_mandante = vermelhos_mandante
        self.vermelhos_visitante = vermelhos_visitante

        self.realizada = realizada

        self.validar_dados()

    def validar_dados(self):
        identificadores = [
            self.id_partida,
            self.id_campeonato,
            self.rodada,
            self.id_mandante,
            self.id_visitante
        ]

        for valor in identificadores:
            if type(valor) is not int or valor <= 0:
                raise ValueError(
                    "Identificador ou rodada inválida."
                )

        if self.id_mandante == self.id_visitante:
            raise ValueError(
                "Uma equipe não pode enfrentar a si mesma."
            )

        cartoes = [
            self.amarelos_mandante,
            self.amarelos_visitante,
            self.vermelhos_mandante,
            self.vermelhos_visitante
        ]

        for quantidade in cartoes:
            if type(quantidade) is not int or quantidade < 0:
                raise ValueError(
                    "Quantidade de cartões inválida."
                )

        if type(self.realizada) is not bool:
            raise ValueError("Situação da partida inválida.")

        if self.realizada:
            for gols in [
                self.gols_mandante,
                self.gols_visitante
            ]:
                if type(gols) is not int or gols < 0:
                    raise ValueError("Placar inválido.")

        else:
            if (
                self.gols_mandante is not None
                or self.gols_visitante is not None
                or any(cartoes)
            ):
                raise ValueError(
                    "Partida não realizada não pode possuir resultado."
                )

    def to_dict(self):
        return {
            "id_partida": self.id_partida,
            "id_campeonato": self.id_campeonato,
            "rodada": self.rodada,
            "id_mandante": self.id_mandante,
            "id_visitante": self.id_visitante,
            "gols_mandante": self.gols_mandante,
            "gols_visitante": self.gols_visitante,
            "amarelos_mandante": self.amarelos_mandante,
            "amarelos_visitante": self.amarelos_visitante,
            "vermelhos_mandante": self.vermelhos_mandante,
            "vermelhos_visitante": self.vermelhos_visitante,
            "realizada": self.realizada
        }

    @classmethod
    def from_dict(cls, dados):
        return cls(**dados)

    def registrar_resultado(
        self, gols_mandante, gols_visitante,
        amarelos_mandante=0, amarelos_visitante=0,
        vermelhos_mandante=0, vermelhos_visitante=0
    ):
        if self.realizada:
            raise ValueError("A partida já possui resultado registrado.")

        self._definir_resultado(
            gols_mandante,
            gols_visitante,
            amarelos_mandante,
            amarelos_visitante,
            vermelhos_mandante,
            vermelhos_visitante
        )

    def corrigir_resultado(
        self, gols_mandante, gols_visitante,
        amarelos_mandante=0, amarelos_visitante=0,
        vermelhos_mandante=0, vermelhos_visitante=0
    ):
        if not self.realizada:
            raise ValueError("A partida ainda não possui resultado.")

        self._definir_resultado(
            gols_mandante,
            gols_visitante,
            amarelos_mandante,
            amarelos_visitante,
            vermelhos_mandante,
            vermelhos_visitante
        )

    def _definir_resultado(
        self, gols_mandante, gols_visitante,
        amarelos_mandante, amarelos_visitante,
        vermelhos_mandante, vermelhos_visitante
    ):
        nova_partida = Partida(
            self.id_partida,
            self.id_campeonato,
            self.rodada,
            self.id_mandante,
            self.id_visitante,
            gols_mandante,
            gols_visitante,
            amarelos_mandante,
            amarelos_visitante,
            vermelhos_mandante,
            vermelhos_visitante,
            realizada=True
        )

        self.gols_mandante = nova_partida.gols_mandante
        self.gols_visitante = nova_partida.gols_visitante

        self.amarelos_mandante = nova_partida.amarelos_mandante
        self.amarelos_visitante = nova_partida.amarelos_visitante

        self.vermelhos_mandante = nova_partida.vermelhos_mandante
        self.vermelhos_visitante = nova_partida.vermelhos_visitante

        self.realizada = True