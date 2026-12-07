def cadastrar(client, nome="Maria Silva", bairro="Centro", **extra):
    dados = {"responsavel": nome, "bairro": bairro, "moradores": "4", "criancas": "2"}
    dados.update(extra)
    return client.post("/familias/nova", data=dados, follow_redirects=True)


def test_paginas_exigem_login(anonimo):
    resposta = anonimo.get("/")
    assert resposta.status_code == 302
    assert "/login" in resposta.headers["Location"]


def test_login_com_senha_errada_nao_entra(anonimo):
    resposta = anonimo.post("/login", data={"senha": "errada"})
    assert resposta.status_code == 200
    assert b"Senha incorreta" in resposta.data


def test_cadastro_de_familia_aparece_na_lista(client):
    resposta = cadastrar(client)
    assert b"Maria Silva" in resposta.data
    assert b"Maria Silva" in client.get("/").data


def test_cadastro_sem_nome_e_recusado(client):
    resposta = cadastrar(client, nome="   ")
    assert b"Informe o nome do respons" in resposta.data
    assert b"Nenhuma fam" in client.get("/").data


def test_valores_invalidos_de_moradores_viram_minimo(client):
    cadastrar(client, moradores="abc", criancas="-3")
    pagina = client.get("/familias/1").data.decode()
    assert "1 pessoa" in pagina
    assert "0 crian" in pagina


def test_busca_por_bairro(client):
    cadastrar(client, nome="Ana", bairro="Vila Nova")
    cadastrar(client, nome="Bruno", bairro="Centro")
    pagina = client.get("/?q=Vila").data.decode()
    assert "Ana" in pagina
    assert "Bruno" not in pagina


def test_registrar_entrega_atualiza_ultima_cesta(client):
    cadastrar(client)
    client.post("/familias/1/entregas", data={"data": "2026-12-01"})
    assert b"2026-12-01" in client.get("/").data


def test_familia_inativa_some_da_lista_padrao(client):
    cadastrar(client)
    client.post("/familias/1/ativar")
    assert b"Maria Silva" not in client.get("/").data
    assert b"Maria Silva" in client.get("/?mostrar=todas").data


def test_excluir_familia_apaga_historico_de_entregas(client):
    cadastrar(client)
    client.post("/familias/1/entregas", data={"data": "2026-12-01"})
    client.post("/familias/1/excluir")
    assert b"Maria Silva" not in client.get("/?mostrar=todas").data


def test_exportar_csv(client):
    cadastrar(client)
    resposta = client.get("/exportar.csv")
    assert resposta.mimetype == "text/csv"
    assert b"Maria Silva" in resposta.data
