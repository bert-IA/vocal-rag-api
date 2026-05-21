from app.llm.generation import generate_response
from app.services.notification import notify_admin
from app.services.search import search_vocaux
from app.services.structuration_demand import structure_missing_request
from sqlalchemy.orm import Session
from app.schemas.vocal_query import VocalSearchRequest, VocalSearchResult


def generate_rag_response(
    request: VocalSearchRequest, db: Session
) -> VocalSearchResult:
    results = search_vocaux(request, db)
    if not results:
        missing_resource = structure_missing_request(request)
        notify_admin(db, missing_resource, request.user_id)

        return VocalSearchResult(
            results=[],
            missing_request=missing_resource,
            message="Aucun audio ne correspond à votre demande. Elle a été transmise à notre équipe.",
            status="demand_sent",
        )

    context = ""
    for i, vocal in enumerate(results, start=1):
        context += f"Vocal {i} ({vocal.main_theme}) :\n{vocal.transcription}\n\n"

    prompt = f"""Tu es un assistant spécialisé en cyberviolence chez les jeunes. 
    Un utilisateur a posé la question suivante : {request.question}
    Voici des ressources audio disponibles :     {context}
    En te basant uniquement sur les ressources :
    1. Rédige une réponse courte et bienveillante en français.
    2. Propose d'écouter l'audio le plus pertinant en citant son thème principal 
    Ne propose pas de continuer la discussion.
    Ne demande pas à l'utilisateur de te répondre.
    La réponse est une information, pas le début d'un échange.
    Ne mentionne pas les numéros de vocaux. Ne dépasse pas 5 phrases."""

    generated_message = generate_response(prompt)

    return VocalSearchResult(
        results=results, message=generated_message, status=f"{len(results)}_results"
    )
