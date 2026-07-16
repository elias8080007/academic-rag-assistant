import json
from pathlib import Path
from typing import List, Dict, Any

from langchain_text_splitters import RecursiveCharacterTextSplitter


PROJECT_ROOT = Path(__file__).resolve().parents[3]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CHUNKS_FILE = PROJECT_ROOT / "data" / "processed" / "chunks.json"


def load_processed_documents() -> List[Dict[str, Any]]:
    """
    Load all processed JSON documents created by loaders.py.
    """
    documents = []

    for file_path in PROCESSED_DIR.glob("*.json"):
        if file_path.name == "chunks.json":
            continue

        with open(file_path, "r", encoding="utf-8") as file:
            documents.append(json.load(file))

    return documents


def create_chunks() -> List[Dict[str, Any]]:
    """
    Split processed documents into smaller chunks.
    Each chunk keeps metadata so we know where the answer came from.
    """
    documents = load_processed_documents()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    all_chunks = []

    for doc in documents:
        text = doc.get("text", "")

        if not text.strip():
            continue

        chunks = text_splitter.split_text(text)

        for index, chunk_text in enumerate(chunks):
            chunk = {
                "id": f"{doc['id']}_chunk_{index}",
                "text": chunk_text,
                "metadata": {
                    "source_id": doc["id"],
                    "title": doc["title"],
                    "url": doc["url"],
                    "source_type": doc["source_type"],
                    "document_type": doc["document_type"],
                    "university": doc["university"],
                    "department": doc["department"],
                    "status": doc["status"],
                    "chunk_index": index
                }
            }

            all_chunks.append(chunk)

    return all_chunks


def save_chunks(chunks: List[Dict[str, Any]]) -> Path:
    """
    Save chunks to a JSON file so we can inspect them.
    """
    with open(CHUNKS_FILE, "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)

    return CHUNKS_FILE


if __name__ == "__main__":
    chunks = create_chunks()
    output_path = save_chunks(chunks)

    print(f"Created {len(chunks)} chunks.")
    print(f"Saved chunks to: {output_path}")