class Equipe:
    UFS_VALIDAS = {
        "AC", "AL", "AP", "AM", "BA", "CE",
        "DF", "ES", "GO", "MA", "MT", "MS",
        "MG", "PA", "PB", "PR", "PE", "PI",
        "RJ", "RN", "RS", "RO", "RR", "SC",
        "SP", "SE", "TO"
    }

    def __init__(self, id, nome, sigla, estado):
        self.id_time = id
        self.nome_time = nome
        self.sigla_time = sigla
        self.estado_time = estado

        self.validar_dados()

        self.nome_time = self.nome_time.strip()
        self.sigla_time = self.sigla_time.upper()
        self.estado_time = self.estado_time.upper()

    def validar_dados(self):
        if type(self.id_time) is not int or self.id_time <= 0:
            raise ValueError(
                "O ID da equipe deve ser um inteiro positivo."
            )

        if not isinstance(self.nome_time, str) or not self.nome_time.strip():
            raise ValueError("O nome da equipe é inválido.")

        if (
            not isinstance(self.sigla_time, str)
            or len(self.sigla_time) != 3
            or not self.sigla_time.isalpha()
        ):
            raise ValueError(
                "A sigla deve possuir exatamente três letras."
            )

        if (
            not isinstance(self.estado_time, str)
            or self.estado_time.upper() not in self.UFS_VALIDAS
        ):
            raise ValueError("A UF informada é inválida.")

    def atualizar_dados(self, nome, sigla, estado):
        nova_equipe = Equipe(
            self.id_time, nome, sigla, estado
        )

        self.nome_time = nova_equipe.nome_time
        self.sigla_time = nova_equipe.sigla_time
        self.estado_time = nova_equipe.estado_time

    def to_dict(self):
        return {
            "id": self.id_time,
            "nome": self.nome_time,
            "sigla": self.sigla_time,
            "estado": self.estado_time
        }

    @classmethod
    def from_dict(cls, dados):
        return cls(
            dados["id"],
            dados["nome"],
            dados["sigla"],
            dados["estado"]
        )