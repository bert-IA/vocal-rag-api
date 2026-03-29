from sqlalchemy import text
from app.schemas.vocal_query import VocalSearchRequest
from ..llm.embeddings import get_embedding
from app.db.session import SessionLocal


def to_pgvector_str(embedding):
    return "[" + ",".join(str(x) for x in embedding) + "]"


def search_vocaux(request: VocalSearchRequest):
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
        AND age_group @> ARRAY[:age_group]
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
