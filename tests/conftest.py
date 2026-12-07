import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import app as app_module  # noqa: E402


def _preparar(tmp_path, monkeypatch, csrf):
    monkeypatch.setitem(app_module.app.config, "DATABASE", str(tmp_path / "teste.db"))
    monkeypatch.setitem(app_module.app.config, "CSRF_ATIVO", csrf)
    app_module.app.config["TESTING"] = True


@pytest.fixture
def client(tmp_path, monkeypatch):
    _preparar(tmp_path, monkeypatch, csrf=False)
    with app_module.app.test_client() as c:
        c.post("/login", data={"senha": app_module.APP_PASSWORD})
        yield c


@pytest.fixture
def anonimo(tmp_path, monkeypatch):
    _preparar(tmp_path, monkeypatch, csrf=False)
    with app_module.app.test_client() as c:
        yield c


@pytest.fixture
def client_csrf(tmp_path, monkeypatch):
    """Cliente com a proteção CSRF ligada, como em produção."""
    _preparar(tmp_path, monkeypatch, csrf=True)
    with app_module.app.test_client() as c:
        yield c


def extrair_token(html):
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
