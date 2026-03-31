from sqlalchemy import text
from app.schemas.vocal_query import VocalSearchRequest
from ..llm.embeddings import get_embedding
from app.db.session import SessionLocal


def to_pgvector_str(embedding: list[float]) -> str:
    """
    Convertit une liste ou un tableau d'embeddings en une chaîne compatible avec le format pgvector de PostgreSQL.

    Args:
        embedding (list[float] | np.ndarray): Vecteur d'embedding à convertir.

    Returns:
        str: Représentation sous forme de chaîne pour insertion dans une colonne pgvector.
    """

    return "[" + ",".join(str(x) for x in embedding) + "]"


def search_vocaux(request: VocalSearchRequest) -> list[dict]:
    """
    Recherche les vocaux les plus similaires à une requête utilisateur dans la base, selon la similarité d'embedding (cosinus).
    <=> retourne 1 - cos similarité

    Args:
        request (VocalSearchRequest): Requête contenant la question et les métadonnées (audience, tranche d'âge, etc.).

    Returns:
        list[dict]: Liste de vocaux (max 2) dont la distance est inférieure à max_distance, triés par similarité.
    """
    question = request.question
    user_age_group = request.age_group
    user_audience = request.audience
    max_distance = request.max_distance
    query_embedding = get_embedding(question)
    print("Embedding question:", query_embedding)
    print("Taille embedding question:", len(query_embedding))
    limit = 2

    if user_audience == "enfant":
        sql = """
        SELECT id, file_name, main_theme, sub_themes, audience, age_group,
        embedding <=> :query_embedding AS distance
        FROM vocaux
        WHERE audience = :audience 
        AND (age_group @> ARRAY[:age_group] OR age_group @> ARRAY['tous âges'])
        ORDER BY distance
        LIMIT :limit
        """
        params = {
            "query_embedding": to_pgvector_str(query_embedding),
            "audience": user_audience,
            "age_group": user_age_group,
            "limit": limit,
        }
    else:
        sql = """
        SELECT id, file_name, main_theme, sub_themes, audience, age_group,
        embedding <=> :query_embedding AS distance
        FROM vocaux
        WHERE audience = :audience
        ORDER BY distance
        LIMIT :limit
        """
        params = {
            "query_embedding": to_pgvector_str(query_embedding),
            "audience": user_audience,
            "limit": limit,
        }

    with SessionLocal() as db:
        results = db.execute(text(sql), params).fetchall()
        for r in results:
            print("Distance:", r.distance)
        filtered = [r for r in results if r.distance < max_distance]
        return [dict(r._mapping) for r in filtered]
