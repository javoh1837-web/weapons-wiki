def test_weapons_index(client):
    assert client.get("/weapons/").status_code == 200
