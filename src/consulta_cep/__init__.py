"""Consulta de endereços pelo CEP usando a API pública do ViaCEP."""

from .viacep import CEPInvalido, CEPNaoEncontrado, Endereco, ErroDeConsulta, buscar_cep, normalizar_cep

__all__ = [
    "CEPInvalido",
    "CEPNaoEncontrado",
    "Endereco",
    "ErroDeConsulta",
    "buscar_cep",
    "normalizar_cep",
]
__version__ = "1.0.0"
