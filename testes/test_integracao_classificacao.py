import json
import pytest

from servicos.gerenciador_equipes import GerenciadorEquipes
from servicos.gerenciador_campeonatos import GerenciadorCampeonatos
from servicos.gerenciador_partidas import GerenciadorPartidas
from servicos.gerenciador_classificacao import Classificacao


@pytest.fixture
def ambiente_integracao(tmp_path):

    arquivo_equipes = tmp_path / "equipes.json"
    arquivo_campeonatos = tmp_path / "campeonatos.json"
    arquivo_partidas = tmp_path / "partidas.json"

    for arquivo in [
        arquivo_equipes,
        arquivo_campeonatos,
        arquivo_partidas
    ]:
        arquivo.write_text("[]", encoding="utf-8")

    gerenciador_equipes = GerenciadorEquipes(
        caminho_arquivo=arquivo_equipes,
        caminho_campeonatos=arquivo_campeonatos
    )

    gerenciador_campeonatos = GerenciadorCampeonatos(
        caminho_arquivo=arquivo_campeonatos,
        gerenciador_equipes=gerenciador_equipes,
        caminho_partidas=arquivo_partidas
    )

    gerenciador_partidas = GerenciadorPartidas(
        caminho_arquivo=arquivo_partidas,
        gerenciador_campeonatos=gerenciador_campeonatos
    )

    classificacao = Classificacao(
        gerenciador_equipes,
        gerenciador_campeonatos,
        gerenciador_partidas
    )

    # Cadastro das equipes

    gremio = gerenciador_equipes.cadastrar_equipe(
        "Grêmio", "GRE", "RS"
    )

    flamengo = gerenciador_equipes.cadastrar_equipe(
        "Flamengo", "FLA", "RJ"
    )

    # Criação do campeonato

    campeonato = gerenciador_campeonatos.criar_campeonato(
        nome="Campeonato Teste",
        temporada=2026,
        formato="TURNO_UNICO",
        vagas_classificacao=1,
        vagas_rebaixamento=1
    )

    # Inscrição das equipes

    gerenciador_campeonatos.inscrever_equipe(
        campeonato.id_campeonato,
        gremio.id_time
    )

    gerenciador_campeonatos.inscrever_equipe(
        campeonato.id_campeonato,
        flamengo.id_time
    )

    # Geração das partidas

    partidas = gerenciador_partidas.gerar_tabela(
        campeonato.id_campeonato
    )

    return {
        "gerenciador_partidas": gerenciador_partidas,
        "classificacao": classificacao,
        "campeonato": campeonato,
        "partida": partidas[0],
        "arquivo_partidas": arquivo_partidas
    }


# TI01 - Registrar resultado e atualizar classificação

def test_registrar_resultado_e_atualizar_classificacao(
    ambiente_integracao
):
    gerenciador = ambiente_integracao["gerenciador_partidas"]
    classificacao = ambiente_integracao["classificacao"]
    campeonato = ambiente_integracao["campeonato"]
    partida = ambiente_integracao["partida"]
    arquivo = ambiente_integracao["arquivo_partidas"]

    gerenciador.registrar_resultado(
        partida.id_partida,
        gols_mandante=3,
        gols_visitante=1,
        amarelos_mandante=2,
        amarelos_visitante=4,
        vermelhos_mandante=0,
        vermelhos_visitante=1
    )

    tabela = classificacao.gerar_classificacao(
        campeonato.id_campeonato
    )

    assert len(tabela) == 2

    lider = tabela[0]
    ultimo = tabela[1]

    # Verificação da equipe vencedora

    assert lider.id_time == partida.id_mandante
    assert lider.posicao == 1
    assert lider.pontos == 3
    assert lider.jogos == 1
    assert lider.vitorias == 1
    assert lider.empates == 0
    assert lider.derrotas == 0
    assert lider.gols_pro == 3
    assert lider.gols_contra == 1
    assert lider.saldo_gols == 2
    assert lider.cartoes_amarelos == 2
    assert lider.cartoes_vermelhos == 0
    assert lider.aproveitamento == 100.0
    assert lider.situacao == "CLASSIFICACAO"

    # Verificação da equipe derrotada

    assert ultimo.id_time == partida.id_visitante
    assert ultimo.posicao == 2
    assert ultimo.pontos == 0
    assert ultimo.jogos == 1
    assert ultimo.vitorias == 0
    assert ultimo.empates == 0
    assert ultimo.derrotas == 1
    assert ultimo.gols_pro == 1
    assert ultimo.gols_contra == 3
    assert ultimo.saldo_gols == -2
    assert ultimo.cartoes_amarelos == 4
    assert ultimo.cartoes_vermelhos == 1
    assert ultimo.aproveitamento == 0.0
    assert ultimo.situacao == "REBAIXAMENTO"

    # Verificação da persistência no JSON

    dados = json.loads(
        arquivo.read_text(encoding="utf-8")
    )

    assert len(dados) == 1
    assert dados[0]["id_partida"] == partida.id_partida
    assert dados[0]["realizada"] is True
    assert dados[0]["gols_mandante"] == 3
    assert dados[0]["gols_visitante"] == 1
    assert dados[0]["amarelos_mandante"] == 2
    assert dados[0]["amarelos_visitante"] == 4
    assert dados[0]["vermelhos_mandante"] == 0
    assert dados[0]["vermelhos_visitante"] == 1


# TI02 - Corrigir resultado e recalcular classificação

def test_corrigir_resultado_e_recalcular_classificacao(
    ambiente_integracao
):
    gerenciador = ambiente_integracao["gerenciador_partidas"]
    classificacao = ambiente_integracao["classificacao"]
    campeonato = ambiente_integracao["campeonato"]
    partida = ambiente_integracao["partida"]
    arquivo = ambiente_integracao["arquivo_partidas"]

    # Registro do resultado inicial

    gerenciador.registrar_resultado(
        partida.id_partida,
        gols_mandante=3,
        gols_visitante=1,
        amarelos_mandante=2,
        amarelos_visitante=4,
        vermelhos_mandante=0,
        vermelhos_visitante=1
    )

    tabela_anterior = classificacao.gerar_classificacao(
        campeonato.id_campeonato
    )

    assert tabela_anterior[0].id_time == partida.id_mandante
    assert tabela_anterior[0].pontos == 3

    # Correção do resultado

    gerenciador.corrigir_resultado(
        partida.id_partida,
        gols_mandante=0,
        gols_visitante=2,
        amarelos_mandante=1,
        amarelos_visitante=3,
        vermelhos_mandante=1,
        vermelhos_visitante=0
    )

    tabela_atualizada = classificacao.gerar_classificacao(
        campeonato.id_campeonato
    )

    assert len(tabela_atualizada) == 2

    lider = tabela_atualizada[0]
    ultimo = tabela_atualizada[1]

    # Verificação da inversão da classificação

    assert lider.id_time == partida.id_visitante
    assert lider.posicao == 1
    assert lider.pontos == 3
    assert lider.jogos == 1
    assert lider.vitorias == 1
    assert lider.derrotas == 0
    assert lider.gols_pro == 2
    assert lider.gols_contra == 0
    assert lider.saldo_gols == 2
    assert lider.cartoes_amarelos == 3
    assert lider.cartoes_vermelhos == 0
    assert lider.situacao == "CLASSIFICACAO"

    assert ultimo.id_time == partida.id_mandante
    assert ultimo.posicao == 2
    assert ultimo.pontos == 0
    assert ultimo.jogos == 1
    assert ultimo.vitorias == 0
    assert ultimo.derrotas == 1
    assert ultimo.gols_pro == 0
    assert ultimo.gols_contra == 2
    assert ultimo.saldo_gols == -2
    assert ultimo.cartoes_amarelos == 1
    assert ultimo.cartoes_vermelhos == 1
    assert ultimo.situacao == "REBAIXAMENTO"

    # Verificação da ausência de dupla contabilização

    assert sum(equipe.jogos for equipe in tabela_atualizada) == 2

    assert sum(equipe.pontos for equipe in tabela_atualizada) == 3

    assert sum(equipe.gols_pro for equipe in tabela_atualizada) == 2

    # Verificação da atualização no JSON

    dados = json.loads(
        arquivo.read_text(encoding="utf-8")
    )

    assert len(dados) == 1
    assert dados[0]["id_partida"] == partida.id_partida
    assert dados[0]["realizada"] is True
    assert dados[0]["gols_mandante"] == 0
    assert dados[0]["gols_visitante"] == 2
    assert dados[0]["amarelos_mandante"] == 1
    assert dados[0]["amarelos_visitante"] == 3
    assert dados[0]["vermelhos_mandante"] == 1
    assert dados[0]["vermelhos_visitante"] == 0