import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from app.auth.routes import get_current_user
from app.database.models import User


router = APIRouter(prefix="/admin", tags=["Admin"])


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = Path(__file__).resolve().parents[1]

SOURCES_FILE = BACKEND_ROOT / "app" / "data" / "sources.json"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def require_admin(current_user: User):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required."
        )


@router.get("/documents")
def list_documents(current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    with open(SOURCES_FILE, "r", encoding="utf-8") as file:
        sources = json.load(file)

    documents = []

    for source in sources:
        processed_file = PROCESSED_DIR / f"{source['id']}.json"

        processing_status = "not_processed"
        text_length = 0

        if processed_file.exists():
            processing_status = "processed"

            with open(processed_file, "r", encoding="utf-8") as file:
                processed_data = json.load(file)
                text_length = len(processed_data.get("text", ""))

        documents.append(
            {
                "id": source["id"],
                "title": source["title"],
                "url": source["url"],
                "document_type": source["document_type"],
                "university": source["university"],
                "department": source["department"],
                "status": source["status"],
                "processing_status": processing_status,
                "text_length": text_length,
            }
        )

    return {
        "total_documents": len(documents),
        "documents": documents,
    }