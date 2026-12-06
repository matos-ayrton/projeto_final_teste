import json
import pytest

from unittest.mock import patch

from servicos.gerenciador_equipes import GerenciadorEquipes
from servicos.gerenciador_campeonatos import GerenciadorCampeonatos
from servicos.gerenciador_partidas import GerenciadorPartidas
from servicos.gerenciador_classificacao import Classificacao
from servicos.resultados import ImportadorResultados
from integracoes.api_resultados import APIResultados


@pytest.fixture
def ambiente_integracao(tmp_path):

    arquivo_equipes = tmp_path / "equipes.json"
    arquivo_campeonatos = tmp_path / "campeonatos.json"
    arquivo_partidas = tmp_path / "partidas.json"
    arquivo_externo = tmp_path / "resultados_externos.json"

    for arquivo in [
        arquivo_equipes,
        arquivo_campeonatos,
        arquivo_partidas,
        arquivo_externo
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

    api = APIResultados(
        caminho_arquivo=arquivo_externo
    )

    importador = ImportadorResultados(
        gerenciador_partidas,
        gerenciador_campeonatos,
        api
    )

    # Cadastro das equipes

    equipes = [
        gerenciador_equipes.cadastrar_equipe(
            "Grêmio", "GRE", "RS"
        ),

        gerenciador_equipes.cadastrar_equipe(
            "Flamengo", "FLA", "RJ"
        ),

        gerenciador_equipes.cadastrar_equipe(
            "Palmeiras", "PAL", "SP"
        )
    ]

    # Criação do campeonato

    campeonato = gerenciador_campeonatos.criar_campeonato(
        nome="Campeonato de Integração",
        temporada=2026,
        formato="TURNO_UNICO",
        vagas_classificacao=1,
        vagas_rebaixamento=1
    )

    for equipe in equipes:
        gerenciador_campeonatos.inscrever_equipe(
            campeonato.id_campeonato,
            equipe.id_time
        )

    partidas = gerenciador_partidas.gerar_tabela(
        campeonato.id_campeonato
    )

    return {
        "gerenciador_partidas": gerenciador_partidas,
        "classificacao": classificacao,
        "importador": importador,
        "campeonato": campeonato,
        "partidas": partidas,
        "arquivo_partidas": arquivo_partidas
    }


def criar_resultado_externo(
    partida,
    gols_mandante=2,
    gols_visitante=1
):
    return {
        "id_campeonato": partida.id_campeonato,
        "id_partida": partida.id_partida,
        "gols_mandante": gols_mandante,
        "gols_visitante": gols_visitante,
        "amarelos_mandante": 2,
        "amarelos_visitante": 3,
        "vermelhos_mandante": 0,
        "vermelhos_visitante": 1
    }


# TI03 - Importar resultados válidos

@patch.object(APIResultados, "consultar_resultados")
def test_importar_resultados_validos(
    mock_api,
    ambiente_integracao
):
    ambiente = ambiente_integracao

    campeonato = ambiente["campeonato"]
    partida = ambiente["partidas"][0]
    importador = ambiente["importador"]
    gerenciador = ambiente["gerenciador_partidas"]
    classificacao = ambiente["classificacao"]
    arquivo = ambiente["arquivo_partidas"]

    resultado_externo = criar_resultado_externo(
        partida, 3, 1
    )

    mock_api.return_value = [resultado_externo]

    retorno = importador.importar_resultados(
        campeonato.id_campeonato
    )

    mock_api.assert_called_once_with(
        campeonato.id_campeonato
    )

    assert retorno["status"] == "sucesso"
    assert retorno["recebidos"] == 1
    assert retorno["importados"] == 1
    assert retorno["ignorados"] == 0

    partida_atualizada = gerenciador.consultar_partida(
        partida.id_partida
    )

    assert partida_atualizada.realizada is True
    assert partida_atualizada.gols_mandante == 3
    assert partida_atualizada.gols_visitante == 1
    assert partida_atualizada.amarelos_mandante == 2
    assert partida_atualizada.amarelos_visitante == 3
    assert partida_atualizada.vermelhos_mandante == 0
    assert partida_atualizada.vermelhos_visitante == 1

    # Verificação da persistência

    dados = json.loads(
        arquivo.read_text(encoding="utf-8")
    )

    partida_salva = next(
        dado for dado in dados
        if dado["id_partida"] == partida.id_partida
    )

    assert partida_salva == partida_atualizada.to_dict()

    # Verificação da classificação

    tabela = classificacao.gerar_classificacao(
        campeonato.id_campeonato
    )

    assert tabela[0].id_time == partida.id_mandante
    assert tabela[0].pontos == 3
    assert tabela[0].jogos == 1
    assert tabela[0].saldo_gols == 2

    assert sum(equipe.jogos for equipe in tabela) == 2
    assert sum(equipe.pontos for equipe in tabela) == 3


# TI04 - Preservar dados diante de falha na API

@patch.object(APIResultados, "consultar_resultados")
def test_falha_na_api_preserva_dados(
    mock_api,
    ambiente_integracao
):
    ambiente = ambiente_integracao

    campeonato = ambiente["campeonato"]
    importador = ambiente["importador"]
    gerenciador = ambiente["gerenciador_partidas"]
    arquivo = ambiente["arquivo_partidas"]

    partida = ambiente["partidas"][0]

    # Registro de um resultado oficial preexistente

    gerenciador.registrar_resultado(
        partida.id_partida, 2, 0
    )

    arquivo_anterior = arquivo.read_bytes()

    partidas_anteriores = [
        partida.to_dict()
        for partida in gerenciador.partidas
    ]

    # Simulação de indisponibilidade da API

    mock_api.side_effect = ConnectionError(
        "API de resultados indisponível."
    )

    with pytest.raises(
        ConnectionError,
        match="API de resultados indisponível"
    ):
        importador.importar_resultados(
            campeonato.id_campeonato
        )

    mock_api.assert_called_once_with(
        campeonato.id_campeonato
    )

    # Verificação dos dados persistidos

    assert arquivo.read_bytes() == arquivo_anterior

    # Verificação dos dados em memória

    partidas_atuais = [
        partida.to_dict()
        for partida in gerenciador.partidas
    ]

    assert partidas_atuais == partidas_anteriores


# TI05 - Rejeitar importação parcialmente inválida

@patch.object(APIResultados, "consultar_resultados")
def test_importacao_parcialmente_invalida(
    mock_api,
    ambiente_integracao
):
    ambiente = ambiente_integracao

    campeonato = ambiente["campeonato"]
    importador = ambiente["importador"]
    gerenciador = ambiente["gerenciador_partidas"]
    arquivo = ambiente["arquivo_partidas"]

    primeira_partida = ambiente["partidas"][0]
    segunda_partida = ambiente["partidas"][1]
    terceira_partida = ambiente["partidas"][2]

    # Resultado oficial que deve ser preservado

    gerenciador.registrar_resultado(
        terceira_partida.id_partida, 1, 1
    )

    arquivo_anterior = arquivo.read_bytes()

    partidas_anteriores = [
        partida.to_dict()
        for partida in gerenciador.partidas
    ]

    resultado_valido = criar_resultado_externo(
        primeira_partida, 3, 1
    )

    resultado_invalido = criar_resultado_externo(
        segunda_partida, -2, 0
    )

    mock_api.return_value = [
        resultado_valido,
        resultado_invalido
    ]

    with pytest.raises(ValueError):
        importador.importar_resultados(
            campeonato.id_campeonato
        )

    mock_api.assert_called_once_with(
        campeonato.id_campeonato
    )

    # Nenhuma alteração deve ocorrer no JSON

    assert arquivo.read_bytes() == arquivo_anterior

    # Nenhuma alteração deve ocorrer em memória

    partidas_atuais = [
        partida.to_dict()
        for partida in gerenciador.partidas
    ]

    assert partidas_atuais == partidas_anteriores

    # Nem mesmo o primeiro resultado deve ser importado

    primeira_atualizada = gerenciador.consultar_partida(
        primeira_partida.id_partida
    )

    segunda_atualizada = gerenciador.consultar_partida(
        segunda_partida.id_partida
    )

    assert primeira_atualizada.realizada is False
    assert segunda_atualizada.realizada is False

    # O resultado oficial anterior deve permanecer

    terceira_atualizada = gerenciador.consultar_partida(
        terceira_partida.id_partida
    )

    assert terceira_atualizada.realizada is True
    assert terceira_atualizada.gols_mandante == 1
    assert terceira_atualizada.gols_visitante == 1


# TI06 - Impedir dupla contabilização na importação

@patch.object(APIResultados, "consultar_resultados")
def test_importacao_duplicada(
    mock_api,
    ambiente_integracao
):
    ambiente = ambiente_integracao

    campeonato = ambiente["campeonato"]
    partida = ambiente["partidas"][0]
    importador = ambiente["importador"]
    classificacao = ambiente["classificacao"]
    gerenciador = ambiente["gerenciador_partidas"]
    arquivo = ambiente["arquivo_partidas"]

    mock_api.return_value = [
        criar_resultado_externo(partida, 2, 1)
    ]

    # Primeira importação

    primeiro_retorno = importador.importar_resultados(
        campeonato.id_campeonato
    )

    assert primeiro_retorno["status"] == "sucesso"
    assert primeiro_retorno["recebidos"] == 1
    assert primeiro_retorno["importados"] == 1
    assert primeiro_retorno["ignorados"] == 0

    arquivo_anterior = arquivo.read_bytes()

    partidas_anteriores = [
        partida.to_dict()
        for partida in gerenciador.partidas
    ]

    tabela_anterior = [
        equipe.to_dict()
        for equipe in classificacao.gerar_classificacao(
            campeonato.id_campeonato
        )
    ]

    # Segunda importação do mesmo resultado

    segundo_retorno = importador.importar_resultados(
        campeonato.id_campeonato
    )

    assert segundo_retorno["status"] == "sucesso"
    assert segundo_retorno["recebidos"] == 1
    assert segundo_retorno["importados"] == 0
    assert segundo_retorno["ignorados"] == 1

    assert mock_api.call_count == 2

    # Verificação da ausência de alterações

    assert arquivo.read_bytes() == arquivo_anterior

    partidas_atuais = [
        partida.to_dict()
        for partida in gerenciador.partidas
    ]

    assert partidas_atuais == partidas_anteriores

    tabela_atual = classificacao.gerar_classificacao(
        campeonato.id_campeonato
    )

    assert [
        equipe.to_dict()
        for equipe in tabela_atual
    ] == tabela_anterior

    # O resultado deve ser contabilizado apenas uma vez

    assert sum(equipe.jogos for equipe in tabela_atual) == 2
    assert sum(equipe.pontos for equipe in tabela_atual) == 3

    assert tabela_atual[0].pontos == 3
    assert tabela_atual[0].jogos == 1