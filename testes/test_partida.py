import pytest

from modelos.partida import Partida


@pytest.fixture
def partida():
    return Partida(
        id_partida=1,
        id_campeonato=1,
        rodada=1,
        id_mandante=1,
        id_visitante=2
    )


# TU01 - Registrar resultado válido

def test_registrar_resultado_valido(partida):

    partida.registrar_resultado(
        gols_mandante=2,
        gols_visitante=1,
        amarelos_mandante=3,
        amarelos_visitante=2,
        vermelhos_mandante=0,
        vermelhos_visitante=1
    )

    assert partida.realizada is True

    assert partida.gols_mandante == 2
    assert partida.gols_visitante == 1

    assert partida.amarelos_mandante == 3
    assert partida.amarelos_visitante == 2

    assert partida.vermelhos_mandante == 0
    assert partida.vermelhos_visitante == 1


# TU02 - Rejeitar placares e cartões inválidos

@pytest.mark.parametrize(
    "resultado",
    [
        (-1, 2, 0, 0, 0, 0),
        (2, -1, 0, 0, 0, 0),
        (1.5, 2, 0, 0, 0, 0),
        ("2", 1, 0, 0, 0, 0),
        (True, 1, 0, 0, 0, 0),
        (2, 1, -1, 0, 0, 0),
        (2, 1, 0, -1, 0, 0),
        (2, 1, 0, 0, -1, 0),
        (2, 1, 0, 0, 0, -1)
    ],
    ids=[
        "gols_mandante_negativos",
        "gols_visitante_negativos",
        "gols_decimais",
        "gols_textuais",
        "gols_booleanos",
        "amarelos_mandante_negativos",
        "amarelos_visitante_negativos",
        "vermelhos_mandante_negativos",
        "vermelhos_visitante_negativos"
    ]
)
def test_registrar_resultado_invalido(partida, resultado):

    estado_anterior = partida.to_dict()

    with pytest.raises(ValueError):
        partida.registrar_resultado(*resultado)

    assert partida.to_dict() == estado_anterior


# TU03 - Impedir registro duplicado

def test_registrar_resultado_duplicado(partida):

    partida.registrar_resultado(2, 1)

    estado_anterior = partida.to_dict()

    with pytest.raises(
        ValueError,
        match="A partida já possui resultado registrado"
    ):
        partida.registrar_resultado(3, 0)

    assert partida.to_dict() == estado_anterior


# TU04 - Corrigir resultado existente

def test_corrigir_resultado(partida):

    partida.registrar_resultado(
        2, 1, 3, 2, 0, 1
    )

    partida.corrigir_resultado(
        1, 3, 2, 4, 1, 0
    )

    assert partida.realizada is True

    assert partida.gols_mandante == 1
    assert partida.gols_visitante == 3

    assert partida.amarelos_mandante == 2
    assert partida.amarelos_visitante == 4

    assert partida.vermelhos_mandante == 1
    assert partida.vermelhos_visitante == 0