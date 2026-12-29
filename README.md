# api-rest-get

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_api-rest-get/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_api-rest-get/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-7%20passed-brightgreen)

Demonstra consumo de API REST com tratamento de erro (timeout, HTTP, rede).

## Como rodar

python run.py

O script `run.py` cria o `.venv` se não existir, instala `requirements.txt`
e executa `api_client.py` com o Python do venv. Funciona em Windows, Linux
e macOS sem ativação manual de shell.

Para ver cada etapa do setup:
python run.py -v

## O que prova

- GET em API REST com `timeout`
- `raise_for_status()` para tratar HTTP 4xx/5xx
- Parsing de JSON
- Tratamento de erro: HTTP, timeout, erro de rede
- Automação de setup cross-platform (venv + install + run) via `run.py`

## Output real

=== Caso feliz ===
{'id': 1, 'name': 'Leanne Graham', 'username': 'Bret', 'email': '<Sincere@april.biz>', 'address': {'street': 'Kulas Light', 'suite': 'Apt. 556', 'city': 'Gwenborough', 'zipcode': '92998-3874', 'geo': {'lat': '-37.3159', 'lng': '81.1496'}}, 'phone': '1-770-736-8031 x56442', 'website': 'hildegard.org', 'company': {'name': 'Romaguera-Crona', 'catchPhrase': 'Multi-layered client-server neural-net', 'bs': 'harness real-time e-markets'}}

=== Caso 404 ===
[ERRO HTTP] 404 para user_id=999999

## Limitação

Não implementei retry, paginação nem cache.
Próximo passo natural seria adicionar backoff exponencial.
