from pathlib import Path
from typing import List, Dict, Any

import chromadb


PROJECT_ROOT = Path(__file__).resolve().parents[3]
CHROMA_DIR = PROJECT_ROOT / "vector_db" / "chroma"
COLLECTION_NAME = "academic_rag_gsu"


def get_chroma_client():
    """
    Create a persistent ChromaDB client.
    Data will be saved inside vector_db/chroma.
    """
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def get_collection(reset: bool = False):
    """
    Get or create the ChromaDB collection.
    If reset=True, delete the old collection first.
    """
    client = get_chroma_client()

    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
            print(f"Deleted old collection: {COLLECTION_NAME}")
        except Exception:
            pass

    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    return collection


def add_chunks_to_chroma(
    chunks: List[Dict[str, Any]],
    embeddings: List[List[float]],
    reset: bool = False
):
    """
    Store chunks, embeddings, and metadata inside ChromaDB.
    """
    collection = get_collection(reset=reset)

    ids = [chunk["id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    print(f"Saved {len(chunks)} chunks into ChromaDB.")
    print(f"Collection count: {collection.count()}")