from unittest.mock import patch
from app.schemas.vocal_query import VocalResult
import uuid


def test_recherche_vocaux_audience_incompatible(client):
    response = client.post(
        "/api/v1/vocaux/search",
        json={
            "question": "mon enfant à reçu un message insultant comment puis-je l'aider",
            "audience": "tous",
        },
    )
    assert response.status_code == 422


def test_recherche_vocaux_reponse_trouvee(client):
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
