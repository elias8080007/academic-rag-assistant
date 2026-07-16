from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.auth.routes import get_current_user, router as auth_router
from app.database.connection import Base, engine
from app.database.models import User
from app.rag.rag_pipeline import generate_answer
from app.admin_routes import router as admin_router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Academic RAG Assistant",
    description="A university academic assistant using RAG, ChromaDB, Gemini, and role-based access.",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(admin_router)

class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=3, ge=1, le=6)


@app.get("/")
def home():
    return {
        "message": "Academic RAG Assistant API is running.",
        "endpoints": {
            "ask": "/ask",
            "docs": "/docs",
            "register": "/auth/register",
            "login": "/auth/login",
            "me": "/auth/me",
        },
    }


@app.post("/ask")
def ask_question(
    request: AskRequest,
    current_user: User = Depends(get_current_user),
):
    result = generate_answer(
        question=request.question,
        top_k=request.top_k,
    )

    result["requested_by"] = {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
    }

    return result