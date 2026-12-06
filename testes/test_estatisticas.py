import pytest

from modelos.partida import Partida
from modelos.estatisticas import Estatisticas


@pytest.fixture
def estatisticas():
    return Estatisticas(
        id_time=1,
        nome_time="Grêmio"
    )


# TU05 - Calcular pontuação por vitória, empate e derrota

@pytest.mark.parametrize(
    "gols_mandante, gols_visitante, id_time, pontos, vitorias, empates, derrotas",
    [
        (3, 1, 1, 3, 1, 0, 0),
        (2, 2, 1, 1, 0, 1, 0),
        (0, 2, 1, 0, 0, 0, 1),
        (1, 3, 2, 3, 1, 0, 0),
        (1, 1, 2, 1, 0, 1, 0),
        (3, 0, 2, 0, 0, 0, 1)
    ],
    ids=[
        "vitoria_mandante",
        "empate_mandante",
        "derrota_mandante",
        "vitoria_visitante",
        "empate_visitante",
        "derrota_visitante"
    ]
)
def test_calcular_pontuacao(
    gols_mandante,
    gols_visitante,
    id_time,
    pontos,
    vitorias,
    empates,
    derrotas
):
    estatisticas = Estatisticas(
        id_time=id_time,
        nome_time="Equipe Teste"
    )

    partida = Partida(
        id_partida=1,
        id_campeonato=1,
        rodada=1,
        id_mandante=1,
        id_visitante=2
    )

    partida.registrar_resultado(
        gols_mandante,
        gols_visitante
    )

    estatisticas.contabilizar_partida(partida)

    assert estatisticas.pontos == pontos
    assert estatisticas.jogos == 1
    assert estatisticas.vitorias == vitorias
    assert estatisticas.empates == empates
    assert estatisticas.derrotas == derrotas


# TU06 - Calcular saldo de gols e aproveitamento

@pytest.mark.parametrize(
    "resultados, pontos, gols_pro, gols_contra, saldo, aproveitamento",
    [
        ([], 0, 0, 0, 0, 0.0),

        ([(3, 1)], 3, 3, 1, 2, 100.0),

        ([(2, 2)], 1, 2, 2, 0, 33.33),

        ([(0, 3)], 0, 0, 3, -3, 0.0),

        ([(3, 1), (2, 2), (0, 1)],
         4, 5, 4, 1, 44.44),

        ([(2, 0), (3, 1), (1, 0)],
         9, 6, 1, 5, 100.0)
    ],
    ids=[
        "nenhuma_partida",
        "saldo_positivo",
        "saldo_zero",
        "saldo_negativo",
        "resultados_variados",
        "aproveitamento_maximo"
    ]
)
def test_calcular_saldo_e_aproveitamento(
    estatisticas,
    resultados,
    pontos,
    gols_pro,
    gols_contra,
    saldo,
    aproveitamento
):
    for indice, resultado in enumerate(resultados, start=1):

        partida = Partida(
            id_partida=indice,
            id_campeonato=1,
            rodada=indice,
            id_mandante=1,
            id_visitante=2
        )

        partida.registrar_resultado(*resultado)

        estatisticas.contabilizar_partida(partida)

    assert estatisticas.jogos == len(resultados)
    assert estatisticas.pontos == pontos
    assert estatisticas.gols_pro == gols_pro
    assert estatisticas.gols_contra == gols_contra
    assert estatisticas.saldo_gols == saldo

    assert estatisticas.aproveitamento == pytest.approx(
        aproveitamento,
        abs=0.001
    )