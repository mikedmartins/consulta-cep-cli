import pytest

from consulta_cep import CEPInvalido, CEPNaoEncontrado, buscar_cep, normalizar_cep

RESPOSTA_PRACA_DA_SE = {
    "cep": "01001-000",
    "logradouro": "Praça da Sé",
    "complemento": "lado ímpar",
    "bairro": "Sé",
    "localidade": "São Paulo",
    "uf": "SP",
    "ddd": "11",
}


def falso(resposta):
    chamadas = []

    def baixar(url, timeout):
        chamadas.append(url)
        return resposta

    baixar.chamadas = chamadas
    return baixar


@pytest.mark.parametrize("entrada", ["01001-000", "01001000", " 01.001-000 "])
def test_normaliza_cep(entrada):
    assert normalizar_cep(entrada) == "01001000"


@pytest.mark.parametrize("entrada", ["", "123", "0100100", "010010000", "abcdefgh"])
def test_rejeita_cep_invalido(entrada):
    with pytest.raises(CEPInvalido):
        normalizar_cep(entrada)


def test_busca_endereco():
    baixar = falso(RESPOSTA_PRACA_DA_SE)
    endereco = buscar_cep("01001-000", baixar=baixar)
    assert baixar.chamadas == ["https://viacep.com.br/ws/01001000/json/"]
    assert endereco.cidade == "São Paulo"
    assert endereco.uf == "SP"
    assert "Praça da Sé, lado ímpar" in endereco.formatado()


@pytest.mark.parametrize("erro", [True, "true"])
def test_cep_nao_encontrado(erro):
    with pytest.raises(CEPNaoEncontrado):
        buscar_cep("99999-999", baixar=falso({"erro": erro}))


def test_cep_invalido_nao_chama_api():
    baixar = falso(RESPOSTA_PRACA_DA_SE)
    with pytest.raises(CEPInvalido):
        buscar_cep("123", baixar=baixar)
    assert baixar.chamadas == []
