class Campeonato:

    FORMATOS_VALIDOS = {
        "TURNO_UNICO",
        "TURNO_E_RETURNO"
    }

    def __init__(
        self, id_campeonato, nome, temporada, formato,
        vagas_classificacao=0, vagas_rebaixamento=0,
        equipes=None
    ):
        self.id_campeonato = id_campeonato
        self.nome = nome
        self.temporada = temporada
        self.formato = formato
        self.vagas_classificacao = vagas_classificacao
        self.vagas_rebaixamento = vagas_rebaixamento
        self.equipes = list(equipes) if equipes is not None else []

        self.validar_dados()

        self.nome = self.nome.strip()
        self.formato = self.formato.upper()

    def validar_dados(self):
        if type(self.id_campeonato) is not int or self.id_campeonato <= 0:
            raise ValueError("ID do campeonato inválido.")

        if not isinstance(self.nome, str) or not self.nome.strip():
            raise ValueError("Nome do campeonato inválido.")

        if type(self.temporada) is not int or self.temporada <= 0:
            raise ValueError("Temporada inválida.")

        if (
            not isinstance(self.formato, str)
            or self.formato.upper() not in self.FORMATOS_VALIDOS
        ):
            raise ValueError("Formato de campeonato inválido.")

        if (
            type(self.vagas_classificacao) is not int
            or self.vagas_classificacao < 0
        ):
            raise ValueError("Quantidade de vagas de classificação inválida.")

        if (
            type(self.vagas_rebaixamento) is not int
            or self.vagas_rebaixamento < 0
        ):
            raise ValueError("Quantidade de vagas de rebaixamento inválida.")

        for id_time in self.equipes:
            if type(id_time) is not int or id_time <= 0:
                raise ValueError("ID de equipe inválido.")

        if len(self.equipes) != len(set(self.equipes)):
            raise ValueError("Existem equipes duplicadas no campeonato.")

    def inscrever_equipe(self, id_time):
        if type(id_time) is not int or id_time <= 0:
            raise ValueError("ID de equipe inválido.")

        if id_time in self.equipes:
            raise ValueError("Equipe já inscrita no campeonato.")

        self.equipes.append(id_time)

    def remover_equipe(self, id_time):
        if id_time not in self.equipes:
            raise ValueError("Equipe não inscrita no campeonato.")

        self.equipes.remove(id_time)

    def to_dict(self):
        return {
            "id": self.id_campeonato,
            "nome": self.nome,
            "temporada": self.temporada,
            "formato": self.formato,
            "vagas_classificacao": self.vagas_classificacao,
            "vagas_rebaixamento": self.vagas_rebaixamento,
            "equipes": self.equipes.copy()
        }

    @classmethod
    def from_dict(cls, dados):
        return cls(
            dados["id"],
            dados["nome"],
            dados["temporada"],
            dados["formato"],
            dados["vagas_classificacao"],
            dados["vagas_rebaixamento"],
            dados["equipes"]
        )