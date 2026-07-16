# Academic RAG Assistant – University Course Advisor

A full-stack RAG-based academic advising portal that helps students ask questions about public Georgia State University documents. The system retrieves relevant document chunks using ChromaDB and generates grounded answers with Gemini, while showing the sources used for each answer.

## Features

- React university-style portal UI
- Student and admin authentication
- JWT-protected sessions
- FastAPI backend
- ChromaDB vector database
- Gemini-powered RAG answers
- Public Georgia State University document sources
- Source cards with relevance labels
- No-context handling to reduce hallucination
- Query normalization for messy student questions

## Tech Stack

- React + Vite
- FastAPI
- SQLite
- SQLAlchemy
- ChromaDB
- Sentence Transformers
- Gemini API
- BeautifulSoup
- PyMuPDF-ready structure

## How to Run

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m app.rag.loaders
python -m app.rag.index_documents
python -m uvicorn app.main:app