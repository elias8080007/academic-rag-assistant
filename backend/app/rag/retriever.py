from app.rag.embeddings import EmbeddingModel
from app.rag.vector_store import get_collection


def search_documents(query: str, top_k: int = 5):
    """
    Search ChromaDB for the most relevant chunks.
    """
    embedding_model = EmbeddingModel()
    query_embedding = embedding_model.embed_query(query)

    collection = get_collection(reset=False)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    return results


def print_search_results(query: str):
    """
    Search and print results in a readable format.
    """
    results = search_documents(query, top_k=5)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    print("\nQuestion:")
    print(query)

    print("\nTop retrieved chunks:")

    for i, document in enumerate(documents):
        metadata = metadatas[i]
        distance = distances[i]

        print("\n" + "=" * 80)
        print(f"Result {i + 1}")
        print(f"Title: {metadata.get('title')}")
        print(f"Document type: {metadata.get('document_type')}")
        print(f"Department: {metadata.get('department')}")
        print(f"URL: {metadata.get('url')}")
        print(f"Distance: {distance}")
        print("-" * 80)
        print(document[:1000])


if __name__ == "__main__":
    test_question = "What courses are included in the computer science program?"
    print_search_results(test_question)