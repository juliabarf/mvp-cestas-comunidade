from conftest import extrair_token
from test_app import cadastrar
import app as app_module


def entrar(c):
    token = extrair_token(c.get("/login").data.decode())
    return c.post("/login", data={"senha": app_module.APP_PASSWORD, "csrf_token": token})


def test_post_sem_token_csrf_e_recusado(client_csrf):
    resposta = client_csrf.post("/login", data={"senha": app_module.APP_PASSWORD})
    assert resposta.status_code == 400


def test_post_com_token_csrf_valido_funciona(client_csrf):
    assert entrar(client_csrf).status_code == 302


def test_cadastro_exige_token_csrf(client_csrf):
    entrar(client_csrf)
    sem_token = client_csrf.post("/familias/nova", data={"responsavel": "Ana"})
    assert sem_token.status_code == 400
    token = extrair_token(client_csrf.get("/familias/nova").data.decode())
    com_token = client_csrf.post("/familias/nova",
                                 data={"responsavel": "Ana", "csrf_token": token})
    assert com_token.status_code == 302


def test_senha_errada_continua_recusada(client_csrf):
    token = extrair_token(client_csrf.get("/login").data.decode())
    resposta = client_csrf.post("/login", data={"senha": "x", "csrf_token": token})
    assert b"Senha incorreta" in resposta.data


def test_data_de_entrega_invalida_e_recusada(client):
    cadastrar(client)
    resposta = client.post("/familias/1/entregas", data={"data": "ontem"},
                           follow_redirects=True)
    assert b"Data inv" in resposta.data
    assert b"Nenhuma cesta entregue" in resposta.data


def test_entrega_para_familia_inexistente_retorna_404(client):
    resposta = client.post("/familias/999/entregas", data={"data": "2026-12-01"})
    assert resposta.status_code == 404


def test_campos_longos_sao_truncados(client):
    cadastrar(client, nome="A" * 500)
    pagina = client.get("/familias/1").data.decode()
    assert "A" * 120 in pagina
    assert "A" * 121 not in pagina


def test_html_digitado_e_escapado(client):
    cadastrar(client, nome="<script>alert(1)</script>")
    pagina = client.get("/familias/1").data.decode()
    assert "<script>alert(1)</script>" not in pagina
    assert "&lt;script&gt;" in pagina
