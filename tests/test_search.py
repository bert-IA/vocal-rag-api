from unittest.mock import patch
import uuid
from app.core.config import settings
from app.core.security import create_access_token
from app.schemas.vocal_query import VocalResult


def test_search_token_absent_retourne_200(client):
    with patch("app.services.rag.search_vocaux") as mock_search:
        user_id = uuid.uuid4()
        mock_search.return_value = [
            VocalResult(
                id=user_id,
                transcription="il était une fois",
                file_path="test.mp3",
                main_theme="violence sur mineur",
                sub_themes=["enfant", "violence"],
                audience="adulte",
                distance=0.3,
            )
        ]  # un vrai VocalResult
        with patch("app.services.rag.generate_response") as mock_gen:
            mock_gen.return_value = "Voici notre réponse."
            response = client.post(
                "/api/v1/vocaux/search",
                json={
                    "question": "mon enfant à reçu un message insultant comment puis-je l'aider",
                    "audience": "adulte",
                },
            )
            assert response.status_code == 200


def test_search_token_invalide_retourne_403(client):
    with patch.object(settings, "service_token", "secret-valide"):
        response = client.post(
            "/api/v1/vocaux/search",
            json={"question": "test", "audience": "adulte"},
            headers={"X-Service-Token": "mauvais-token"},
        )
    assert response.status_code == 403


def test_search_token_valide_retourne_200(client):
    user_id = uuid.uuid4()
    with patch.object(settings, "service_token", "secret-valide"):  # 1. token actif
        with patch(
            "app.services.rag.search_vocaux"
        ) as mock_search:  # 2. recherche mockée
            mock_search.return_value = [
                VocalResult(
                    id=user_id,
                    transcription="il était une fois",
                    file_path="test.mp3",
                    main_theme="violence sur mineur",
                    sub_themes=["enfant", "violence"],
                    audience="adulte",
                    distance=0.3,
                )
            ]
            with patch(
                "app.services.rag.generate_response"
            ) as mock_gen:  # 3. gemini mocké
                mock_gen.return_value = "Voici notre réponse."
                response = client.post(
                    "/api/v1/vocaux/search",
                    json={"question": "test", "audience": "adulte"},
                    headers={"X-Service-Token": "secret-valide"},
                )  # 4. un seul appel
    assert response.status_code == 200


def test_search_jwt_valide_retourne_200(client):
    user_id = uuid.uuid4()
    token = create_access_token({"sub": "1", "role": "admin"})
    with patch.object(settings, "service_token", "secret-valide"):
        with patch("app.services.rag.search_vocaux") as mock_search:
            mock_search.return_value = [
                VocalResult(
                    id=user_id,
                    transcription="il était une fois",
                    file_path="test.mp3",
                    main_theme="violence sur mineur",
                    sub_themes=["enfant", "violence"],
                    audience="adulte",
                    distance=0.3,
                )
            ]
            with patch("app.services.rag.generate_response") as mock_gen:
                mock_gen.return_value = "Réponse générée."
                response = client.post(
                    "/api/v1/vocaux/search",
                    json={"question": "test", "audience": "adulte"},
                    headers={"Authorization": f"Bearer {token}"},
                )
    assert response.status_code == 200


def test_search_jwt_invalide_retourne_403(client):
    with patch.object(settings, "service_token", "secret-valide"):
        response = client.post(
            "/api/v1/vocaux/search",
            json={"question": "test", "audience": "adulte"},
            headers={"Authorization": "Bearer token.faux.invalide"},
        )
    assert response.status_code == 403


def test_search_audience_invalide(client):
    response = client.post(
        "/api/v1/vocaux/search",
        json={
            "question": "comment faire si je reçois un message insultant",
            "audience": "inconnu",  # ← enum invalide
        },
    )
    assert response.status_code == 422


def test_search_question_vide(client):
    response = client.post(
        "/api/v1/vocaux/search",
        json={
            "question": "",  # ← champ vide
            "audience": "adulte",
        },
    )
    assert response.status_code == 422
