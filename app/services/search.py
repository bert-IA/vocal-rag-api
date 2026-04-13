from typing import List
from app.storage.local import get_file_path
from sqlalchemy import text
from app.schemas.vocal_query import VocalResult, VocalSearchRequest, VocalSearchResult
from ..llm.embeddings import get_embedding
from sqlalchemy.orm import Session


def to_pgvector_str(embedding: list[float]) -> str:
    """
    Convertit une liste ou un tableau d'embeddings en une chaîne compatible avec le format pgvector de PostgreSQL.

    Args:
        embedding (list[float] | np.ndarray): Vecteur d'embedding à convertir.

    Returns:
        str: Représentation sous forme de chaîne pour insertion dans une colonne pgvector.
    """

    return "[" + ",".join(str(x) for x in embedding) + "]"


def search_vocaux(request: VocalSearchRequest, db: Session) -> list[VocalResult]:
    """
    Recherche les vocaux les plus similaires à une requête utilisateur dans la base, selon la similarité d'embedding (cosinus).
    <=> retourne 1 - cos similarité

    Args:
        request (VocalSearchRequest): Requête contenant la question et les métadonnées (audience, tranche d'âge, etc.).

    Returns:
        list[dict]: Liste de vocaux (max 2) dont la distance est inférieure à max_distance, triés par similarité.
    """
    user_age_group = request.age_group
    user_audience = request.audience
    max_distance = request.max_distance
    question = request.question
    query_embedding = get_embedding(question)
    if not query_embedding:
        raise ValueError("Embedding invalide : vide ou None")
    limit = request.limit

    if user_audience == "enfant":
        if user_age_group:
            sql = """
            SELECT id, transcription, file_name, main_theme, sub_themes, audience, age_group,
            embedding <=> :query_embedding AS distance
            FROM vocaux
            WHERE audience = :audience 
            AND (age_group @> ARRAY[:age_group] OR age_group @> ARRAY['tous âges'])
            AND transcription IS NOT NULL
            AND embedding <=> :query_embedding < :max_distance
            ORDER BY distance
            LIMIT :limit
            """
            params = {
                "query_embedding": to_pgvector_str(query_embedding),
                "audience": user_audience,
                "age_group": user_age_group,
                "limit": limit,
                "max_distance": max_distance,
            }
        else:
            sql = """
            SELECT id, transcription, file_name, main_theme, sub_themes, audience, age_group,
            embedding <=> :query_embedding AS distance
            FROM vocaux
            WHERE audience = :audience 
            AND age_group @> ARRAY['tous âges']
            AND transcription IS NOT NULL
            AND embedding <=> :query_embedding < :max_distance
            ORDER BY distance
            LIMIT :limit
            """
            params = {
                "query_embedding": to_pgvector_str(query_embedding),
                "audience": user_audience,
                "limit": limit,
                "max_distance": max_distance,
            }

    else:
        sql = """
        SELECT id, transcription, file_name, main_theme, sub_themes, audience, age_group,
        embedding <=> :query_embedding AS distance
        FROM vocaux
        WHERE audience = :audience
        AND transcription IS NOT NULL
        AND embedding <=> :query_embedding < :max_distance
        ORDER BY distance
        LIMIT :limit
        """
        params = {
            "query_embedding": to_pgvector_str(query_embedding),
            "audience": user_audience,
            "limit": limit,
            "max_distance": max_distance,
        }

    results = db.execute(text(sql), params).mappings().all()
    vocal_results = [
        VocalResult(
            id=row["id"],
            transcription=row["transcription"],
            file_path=get_file_path(row["file_name"]),
            main_theme=row["main_theme"],
            sub_themes=row["sub_themes"],
            audience=row["audience"],
            distance=row["distance"],
        )
        for row in results
    ]

    return vocal_results


def format_vocal_search_response(results: List[VocalResult]) -> VocalSearchResult:
    """
    Formate la réponse à une recherche de vocaux pour l'API RAG.

    Selon le nombre de résultats trouvés, construit un message et un status adaptés pour le front :
    - Aucun résultat : message d'aide à la reformulation, status "no_result"
    - Un résultat : message de suggestion, status "1_result"
    - Plusieurs résultats : message générique, status "<n>_results"

    Args:
        results (List[VocalResult]): Liste des vocaux trouvés par search_vocaux (peut être vide)
        question (str): Question posée par l'utilisateur (utilisée pour personnaliser le message si besoin)

    Returns:
        VocalSearchResult: Objet structuré contenant la liste des vocaux, un message et un status pour le front.
    """
    if not results:
        message = "Je n'ai pas trouvé d'audio réellement adapté à ta question. Je peux t'aider à formuler une demande"
        status = "no_result"
    elif len(results) == 1:
        message = "Un enregistrement semble répondre à ta question."
        status = "1_result"
    else:
        message = f"{len(results)} audios semblent répondre à ta demande. Voici celui qui me semble le plus pertinent."
        status = f"{len(results)}_results"
    return VocalSearchResult(results=results, message=message, status=status)
