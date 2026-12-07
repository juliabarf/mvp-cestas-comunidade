import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import app as app_module  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app_module.app.config, "DATABASE", str(tmp_path / "teste.db"))
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        c.post("/login", data={"senha": app_module.APP_PASSWORD})
        yield c


@pytest.fixture
def anonimo(tmp_path, monkeypatch):
    monkeypatch.setitem(app_module.app.config, "DATABASE", str(tmp_path / "teste.db"))
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c
