from test_app import cadastrar


def test_relatorio_agrupa_cestas_por_bairro(client):
    cadastrar(client, nome="Ana", bairro="Centro")
    cadastrar(client, nome="Bruno", bairro="Centro")
    cadastrar(client, nome="Carla", bairro="Vila Nova")
    client.post("/familias/1/entregas", data={"data": "2026-11-05"})
    client.post("/familias/2/entregas", data={"data": "2026-11-20"})
    client.post("/familias/3/entregas", data={"data": "2026-11-21"})
    pagina = client.get("/relatorio?mes=2026-11").data.decode()
    assert "Centro" in pagina and "Vila Nova" in pagina
    assert "<th>3</th>" in pagina


def test_relatorio_ignora_entregas_de_outros_meses(client):
    cadastrar(client)
    client.post("/familias/1/entregas", data={"data": "2026-10-30"})
    pagina = client.get("/relatorio?mes=2026-11").data.decode()
    assert "Nenhuma cesta registrada" in pagina


def test_relatorio_com_mes_invalido_usa_mes_atual(client):
    assert client.get("/relatorio?mes=lixo").status_code == 200


def test_familia_sem_bairro_aparece_como_sem_bairro(client):
    cadastrar(client, bairro="")
    client.post("/familias/1/entregas", data={"data": "2026-11-05"})
    assert b"Sem bairro" in client.get("/relatorio?mes=2026-11").data
