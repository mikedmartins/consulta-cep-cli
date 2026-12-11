import json
import re
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Callable

URL_VIACEP = "https://viacep.com.br/ws/{cep}/json/"


class ErroDeConsulta(Exception):
    """Falha ao falar com o ViaCEP (rede, tempo esgotado ou resposta inválida)."""


class CEPInvalido(ValueError):
    """O CEP informado não tem 8 dígitos."""


class CEPNaoEncontrado(LookupError):
    """O ViaCEP não tem endereço para o CEP informado."""


@dataclass(frozen=True)
class Endereco:
    cep: str
    logradouro: str
    complemento: str
    bairro: str
    cidade: str
    uf: str
    ddd: str

    def to_dict(self) -> dict:
        return asdict(self)

    def formatado(self) -> str:
        linha1 = ", ".join(p for p in (self.logradouro, self.complemento) if p)
        linha2 = " - ".join(p for p in (self.bairro, f"{self.cidade}/{self.uf}") if p)
        linhas = [linha1, linha2, f"CEP {self.cep}"]
        if self.ddd:
            linhas.append(f"DDD {self.ddd}")
        return "\n".join(l for l in linhas if l)


def normalizar_cep(cep: str) -> str:
    """Remove pontuação e confere se sobram 8 dígitos."""
    digitos = re.sub(r"\D", "", cep or "")
    if len(digitos) != 8:
        raise CEPInvalido(f"CEP inválido: '{cep}'. Informe 8 dígitos, como 01001-000.")
    return digitos


def _baixar_json(url: str, timeout: float) -> dict:
    requisicao = urllib.request.Request(url, headers={"User-Agent": "consulta-cep-cli/1.0"})
    try:
        with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
            return json.loads(resposta.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 400:
            raise CEPInvalido("O ViaCEP recusou o formato do CEP.") from exc
        raise ErroDeConsulta(f"O ViaCEP respondeu com erro HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ErroDeConsulta("Não foi possível conectar ao ViaCEP. Verifique sua internet.") from exc
    except json.JSONDecodeError as exc:
        raise ErroDeConsulta("O ViaCEP devolveu uma resposta inválida.") from exc


def buscar_cep(
    cep: str,
    timeout: float = 10.0,
    baixar: Callable[[str, float], dict] = _baixar_json,
) -> Endereco:
    """Consulta um CEP e devolve o endereço.

    O parâmetro ``baixar`` existe para os testes trocarem a chamada de rede.
    """
    digitos = normalizar_cep(cep)
    dados = baixar(URL_VIACEP.format(cep=digitos), timeout)
    if str(dados.get("erro", "")).lower() == "true":
        raise CEPNaoEncontrado(f"CEP {digitos[:5]}-{digitos[5:]} não encontrado.")
    return Endereco(
        cep=dados.get("cep", f"{digitos[:5]}-{digitos[5:]}"),
        logradouro=dados.get("logradouro", ""),
        complemento=dados.get("complemento", ""),
        bairro=dados.get("bairro", ""),
        cidade=dados.get("localidade", ""),
        uf=dados.get("uf", ""),
        ddd=dados.get("ddd", ""),
    )
