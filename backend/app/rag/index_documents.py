from app.rag.chunker import create_chunks, save_chunks
from app.rag.embeddings import EmbeddingModel
from app.rag.vector_store import add_chunks_to_chroma


def main():
    print("Creating chunks...")
    chunks = create_chunks()
    save_chunks(chunks)

    if not chunks:
        print("No chunks were created. Check the processed documents.")
        return

    print(f"Total chunks: {len(chunks)}")

    texts = [chunk["text"] for chunk in chunks]

    print("Creating embeddings...")
    embedding_model = EmbeddingModel()
    embeddings = embedding_model.embed_texts(texts)

    print("Saving to ChromaDB...")
    add_chunks_to_chroma(
        chunks=chunks,
        embeddings=embeddings,
        reset=True
    )

    print("Indexing completed successfully.")


if __name__ == "__main__":
    main()