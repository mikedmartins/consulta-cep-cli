import json

from consulta_cep import CEPNaoEncontrado, Endereco
from consulta_cep.cli import main

ENDERECO = Endereco("01001-000", "Praça da Sé", "", "Sé", "São Paulo", "SP", "11")


def buscar_falso(cep, timeout):
    if cep.startswith("9"):
        raise CEPNaoEncontrado("CEP 99999-999 não encontrado.")
    return ENDERECO


def test_saida_em_texto(capsys):
    assert main(["01001-000"], buscar=buscar_falso) == 0
    saida = capsys.readouterr().out
    assert "Praça da Sé" in saida
    assert "São Paulo/SP" in saida


def test_saida_em_json(capsys):
    assert main(["01001-000", "--json"], buscar=buscar_falso) == 0
    dados = json.loads(capsys.readouterr().out)
    assert dados["cidade"] == "São Paulo"


def test_varios_ceps_com_um_nao_encontrado(capsys):
    assert main(["01001-000", "99999-999", "--json"], buscar=buscar_falso) == 2
    dados = json.loads(capsys.readouterr().out)
    assert len(dados) == 2
    assert "erro" in dados[1]


def test_cep_invalido_retorna_1(capsys):
    assert main(["123"]) == 1
    assert "CEP inválido" in capsys.readouterr().err
