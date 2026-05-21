def test_demands_liste_sans_token(client):
    response = client.get("/demands/")
    assert response.status_code == 401


def test_demands_liste_avec_token(client, admin_user):
    # Étape 1 : se connecter pour obtenir un token
    login_response = client.post(
        "/auth/login",
        json={
            "email": "essaitest@gmail.com",
            "password": "motdepassetest",
        },
    )
    token = login_response.json()["access_token"]  # extraire la valeur du token

    # Étape 2 : appeler la route protégée avec le token
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/demands/", headers=headers)

    assert response.status_code == 200
    assert isinstance(response.json(), list)
