def test_search_audience_invalide(client):
    response = client.post(
        "/vocaux/search",
        json={
            "question": "comment faire si je reçois un message insultant",
            "audience": "inconnu",  # ← enum invalide
        },
    )
    assert response.status_code == 422


def test_search_question_vide(client):
    response = client.post(
        "/vocaux/search",
        json={
            "question": "",  # ← champ vide
            "audience": "adulte",
        },
    )
    assert response.status_code == 422
