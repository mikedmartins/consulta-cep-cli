# Consulta CEP CLI

Ferramenta de linha de comando para consultar endereços pelo CEP, usando a API pública do [ViaCEP](https://viacep.com.br). Sem dependências externas: só a biblioteca padrão do Python.

![CI](https://github.com/mikedmartins/consulta-cep-cli/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

## Funcionalidades

- Consulta um ou vários CEPs de uma vez
- Aceita CEP com ou sem traço (`01001-000` ou `01001000`)
- Saída em texto ou em JSON (`--json`)
- Mensagens claras para CEP inválido, CEP não encontrado e falha de rede
- Códigos de saída para usar em scripts: `0` ok, `1` erro, `2` CEP não encontrado

## Instalação

```bash
git clone https://github.com/mikedmartins/consulta-cep-cli.git
cd consulta-cep-cli
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Uso

```bash
cep 01001-000
```

```
Praça da Sé, lado ímpar
Sé - São Paulo/SP
CEP 01001-000
DDD 11
```

```bash
cep 01001000 60165121 --json
```

Também funciona sem instalar: `python -m consulta_cep 01001-000` (a partir da pasta `src`).

## Usando como biblioteca

```python
from consulta_cep import buscar_cep

endereco = buscar_cep("01001-000")
print(endereco.cidade, endereco.uf)
```

## Testes

Os testes não acessam a internet: a chamada ao ViaCEP é substituída por uma função falsa.

```bash
pip install -e ".[dev]"
pytest -v
```

## Estrutura

```
src/consulta_cep/
├── viacep.py     # consulta e validação do CEP
├── cli.py        # interface de linha de comando
└── __main__.py   # permite python -m consulta_cep
tests/
```

## Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).

---

Feito por Mike Martins · Fortaleza, CE
