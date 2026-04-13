import json

from app.schemas.vocal_query import MissingResourceRequest, VocalSearchRequest
from app.llm.generation import generate_response


def structure_missing_request(request: VocalSearchRequest) -> MissingResourceRequest:
    original_question = request.question
    audience = request.audience
    age_group = request.age_group

    prompt = f"""
    Tu es un assistant expert en cyberviolence chez les jeunes. 
    Un utilisateur a cherché une ressource audio sur ce sujet mais aucun contenu n'existe encore.
    Ta mission est de structurer cette demande pour qu'un administrateur puisse créer le vocal manquant.

    Demande de l'utilisateur : {original_question}
    Public cible : {audience}
    Tranche d'âge : {age_group if age_group else "non précisée — tous âges"}

    Génère un JSON exclusivement avec ces 4 champs :
        - "user_need" : ce que l'utilisateur cherche vraiment, reformulé en une phrase claire et concise
        - "main_theme" : le thème principal en une courte phrase, fidèle au sens de la demande, utile pour titrer le vocal à créer
        - "keywords" : liste de 3 à 5 mots-clés précis qui caractérisent la demande
        - "reformulation" : phrase de confirmation destinée à l'utilisateur, formulée à la deuxième personne (ex: "Vous cherchez un vocal qui explique...")

    Retourne un JSON exclusivement en suivant cet exemple :
    {{
    "user_need": "comprendre comment réagir face à un message insultant reçu sur les réseaux sociaux",
    "main_theme": "réagir face à un message insultant en ligne",
    "keywords": ["cyberharcèlement", "message insultant", "réseaux sociaux", "réaction"],
    "reformulation": "Vous cherchez un vocal qui explique comment réagir calmement face à un message blessant reçu en ligne."
    }}
    
    """
    response_text = generate_response(prompt)
    if not response_text:
        raise ValueError("Réponse vide de Gemini")

    start = response_text.find("{")
    end = response_text.rfind("}") + 1
    data = json.loads(response_text[start:end])
    data["original_question"] = original_question
    data["audience"] = audience
    data["age_group"] = age_group
    return MissingResourceRequest(**data)
