"""Testes offline de api_client.py — requests mockado."""

import pytest
import requests

import api_client


class FakeResponse:
    """Resposta mínima compatível com o que api_client usa."""

    def __init__(self, payload: dict, status: int = 200) -> None:
        self._payload = payload
        self.status_code = status

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"erro {self.status_code}", response=self)

    def json(self) -> dict:
        return self._payload


def test_buscar_usuario_feliz(monkeypatch: pytest.MonkeyPatch) -> None:
    chamadas = []

    def fake_get(url: str, timeout: int | None = None) -> FakeResponse:
        chamadas.append((url, timeout))
        return FakeResponse({"id": 1, "name": "Leanne"})

    monkeypatch.setattr(api_client.requests, "get", fake_get)
    assert api_client.buscar_usuario(1) == {"id": 1, "name": "Leanne"}
    assert chamadas == [(f"{api_client.BASE_URL}/users/1", 5)]


def test_buscar_usuario_http_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api_client.requests, "get", lambda *a, **k: FakeResponse({}, status=404))
    with pytest.raises(requests.HTTPError):
        api_client.buscar_usuario(999)


def test_seguro_caso_feliz(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api_client.requests, "get", lambda *a, **k: FakeResponse({"id": 2}))
    assert api_client.buscar_usuario_seguro(2) == {"id": 2}


def test_seguro_404_retorna_none(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(api_client.requests, "get", lambda *a, **k: FakeResponse({}, status=404))
    assert api_client.buscar_usuario_seguro(999999) is None
    assert "[ERRO HTTP] 404" in capsys.readouterr().out


def test_seguro_http_error_sem_response(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def fake_get(*a, **k):
        raise requests.HTTPError("sem response")

    monkeypatch.setattr(api_client.requests, "get", fake_get)
    assert api_client.buscar_usuario_seguro(1) is None
    assert "[ERRO HTTP] ?" in capsys.readouterr().out


def test_seguro_timeout(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def fake_get(*a, **k):
        raise requests.Timeout("lento")

    monkeypatch.setattr(api_client.requests, "get", fake_get)
    assert api_client.buscar_usuario_seguro(1) is None
    assert "[TIMEOUT]" in capsys.readouterr().out


def test_seguro_erro_rede(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def fake_get(*a, **k):
        raise requests.ConnectionError("sem rede")

    monkeypatch.setattr(api_client.requests, "get", fake_get)
    assert api_client.buscar_usuario_seguro(1) is None
    assert "[ERRO REDE]" in capsys.readouterr().out
