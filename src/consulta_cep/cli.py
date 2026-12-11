import argparse
import json
import sys

from . import __version__
from .viacep import CEPInvalido, CEPNaoEncontrado, ErroDeConsulta, buscar_cep

SAIDA_OK = 0
SAIDA_ERRO = 1
SAIDA_NAO_ENCONTRADO = 2


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cep",
        description="Consulta endereços pelo CEP usando a API pública do ViaCEP.",
    )
    parser.add_argument("ceps", nargs="+", metavar="CEP", help="um ou mais CEPs (com ou sem traço)")
    parser.add_argument("--json", action="store_true", help="mostra o resultado em JSON")
    parser.add_argument("--timeout", type=float, default=10.0, help="tempo máximo por consulta, em segundos")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None, buscar=buscar_cep) -> int:
    args = criar_parser().parse_args(argv)
    codigo = SAIDA_OK
    resultados = []

    for cep in args.ceps:
        try:
            endereco = buscar(cep, timeout=args.timeout)
        except CEPNaoEncontrado as exc:
            codigo = max(codigo, SAIDA_NAO_ENCONTRADO)
            resultados.append({"cep": cep, "erro": str(exc)})
            if not args.json:
                print(str(exc), file=sys.stderr)
            continue
        except (CEPInvalido, ErroDeConsulta) as exc:
            codigo = max(codigo, SAIDA_ERRO)
            resultados.append({"cep": cep, "erro": str(exc)})
            if not args.json:
                print(str(exc), file=sys.stderr)
            continue

        resultados.append(endereco.to_dict())
        if not args.json:
            if len(resultados) > 1:
                print()
            print(endereco.formatado())

    if args.json:
        saida = resultados[0] if len(resultados) == 1 else resultados
        print(json.dumps(saida, ensure_ascii=False, indent=2))
    return codigo


if __name__ == "__main__":
    sys.exit(main())
