from .client import client
from app.core.config import settings


def get_embedding(text: str) -> list[float]:
    """
    vectorise un texte

    Args:
        texte (str): texte à vectoriser

    Returns:
        list[float]: un vecteur
    """

    result = client.models.embed_content(model=settings.embedding_model, contents=text)
    return result.embeddings[0].values
