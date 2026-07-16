from typing import List

from sentence_transformers import SentenceTransformer


_MODEL_CACHE = None


def get_embedding_model(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    """
    Load the embedding model once and reuse it.
    """
    global _MODEL_CACHE

    if _MODEL_CACHE is None:
        print(f"Loading embedding model: {model_name}")
        _MODEL_CACHE = SentenceTransformer(model_name)

    return _MODEL_CACHE


class EmbeddingModel:
    """
    Wrapper around SentenceTransformer.
    This converts text into numerical vectors.
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model = get_embedding_model(model_name)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        embeddings = self.model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )

        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        embedding = self.model.encode(
            query,
            convert_to_numpy=True
        )

        return embedding.tolist()