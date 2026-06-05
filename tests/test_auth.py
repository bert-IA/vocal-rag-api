def test_login_email_inconnu_retourne_401(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "test@gmail.com",
            "password": "motdepassetest",
        },
    )
    assert response.status_code == 401


def test_login_mauvais_password_retourne_401(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "essaitest@gmail.com",
            "password": "motdepasstest",
        },
    )
    assert response.status_code == 401


def test_login_succes(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "essaitest@gmail.com",
            "password": "motdepassetest",
        },
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
