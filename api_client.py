"""Consumo de API REST com tratamento de erro (timeout, HTTP, rede)."""

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


def buscar_usuario(user_id: int) -> dict:
    """Busca usuário por ID. Levanta HTTPError em 4xx/5xx e Timeout em lentidão."""
    resp = requests.get(f"{BASE_URL}/users/{user_id}", timeout=5)
    resp.raise_for_status()
    return resp.json()


def buscar_usuario_seguro(user_id: int) -> dict | None:
    """Wrapper que captura erros e retorna None em falha. Não levanta exceção."""
    try:
        return buscar_usuario(user_id)
    except requests.HTTPError as e:
        status = e.response.status_code if e.response is not None else "?"
        print(f"[ERRO HTTP] {status} para user_id={user_id}")
    except requests.Timeout:
        print(f"[TIMEOUT] user_id={user_id}")
    except requests.RequestException as e:
        print(f"[ERRO REDE] {e}")
    return None


if __name__ == "__main__":
    print("=== Caso feliz ===")
    print(buscar_usuario_seguro(1))

    print("\n=== Caso 404 ===")
    buscar_usuario_seguro(999999)

    # LIMITAÇÃO: sem retry, sem paginação, sem cache.
    # Próximo passo: backoff exponencial e testes com mock.