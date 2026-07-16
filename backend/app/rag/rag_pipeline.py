from typing import Dict, Any, List

from google import genai
from google.genai.errors import ServerError, ClientError

from app.core.config import GEMINI_API_KEY, GEMINI_MODEL
from app.rag.retriever import search_documents


MAX_DISTANCE = 1.25
import re


def normalize_question(question: str) -> str:
    """
    Improve short, messy, or misspelled student questions before retrieval.
    This helps the retriever find better university document chunks.
    """
    normalized = question.strip()

    replacements = {
        r"\bcs\b": "computer science",
        r"\bcsc\b": "computer science course",
        r"\btution\b": "tuition",
        r"\baply\b": "apply",
        r"\baplly\b": "apply",
        r"\bscince\b": "science",
        r"\bacadmic\b": "academic",
        r"\bcalender\b": "calendar",
        r"\bfinacial\b": "financial",
        r"\bforth-year\b": "fourth-year",
        r"\b4 year\b": "four-year",
    }

    for pattern, replacement in replacements.items():
        normalized = re.sub(
            pattern,
            replacement,
            normalized,
            flags=re.IGNORECASE,
        )

    # Handle common vague course questions
    lower_question = normalized.lower()

    if "computer science courses" in lower_question and "plan" not in lower_question:
        normalized += " in the B.S. Computer Science four-year plan"

    if "freshman" in lower_question and "computer science" in lower_question:
        normalized += " in the B.S. Computer Science four-year plan"

    if "senior" in lower_question and "computer science" in lower_question:
        normalized += " in the B.S. Computer Science four-year plan"

    return normalized

def build_context(results: Dict[str, Any]) -> str:
    """
    Convert retrieved ChromaDB results into a readable context block for Gemini.
    Weak and duplicate results are filtered out.
    """
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    context_parts = []
    source_number = 1
    seen_urls = set()

    for i, document in enumerate(documents):
        metadata = metadatas[i]
        distance = distances[i]
        url = metadata.get("url")

        if distance > MAX_DISTANCE:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)

        context_parts.append(
            f"""
[Source {source_number}]
Title: {metadata.get("title")}
Document type: {metadata.get("document_type")}
Department: {metadata.get("department")}
University: {metadata.get("university")}
URL: {metadata.get("url")}
Distance: {distance}

Content:
{document}
"""
        )

        source_number += 1

    return "\n".join(context_parts)


def build_sources(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Prepare only strong and unique sources.
    """
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    sources = []
    source_number = 1
    seen_urls = set()

    for i, metadata in enumerate(metadatas):
        distance = distances[i]
        url = metadata.get("url")

        if distance > MAX_DISTANCE:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)

        sources.append(
            {
                "source_number": source_number,
                "title": metadata.get("title"),
                "document_type": metadata.get("document_type"),
                "department": metadata.get("department"),
                "university": metadata.get("university"),
                "url": metadata.get("url"),
                "distance": distance,
            }
        )

        source_number += 1

    return sources


def build_sources(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Prepare only strong/relevant sources.
    """
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    sources = []
    source_number = 1

    for i, metadata in enumerate(metadatas):
        distance = distances[i]

        if distance > MAX_DISTANCE:
            continue

        sources.append(
            {
                "source_number": source_number,
                "title": metadata.get("title"),
                "document_type": metadata.get("document_type"),
                "department": metadata.get("department"),
                "university": metadata.get("university"),
                "url": metadata.get("url"),
                "distance": distance,
            }
        )

        source_number += 1

    return sources


def generate_answer(question: str, top_k: int = 3) -> Dict[str, Any]:
    """
    Full RAG pipeline:
    question -> retrieve chunks -> filter weak chunks -> Gemini answer -> sources.
    """
    if not GEMINI_API_KEY:
        raise ValueError(
            "Missing GEMINI_API_KEY. Make sure backend/.env contains your key."
        )

    normalized_question = normalize_question(question)
    results = search_documents(normalized_question, top_k=top_k)
    context = build_context(results)
    sources = build_sources(results)

    if not context.strip():
        return {
            "question": question,
            "answer": "The available documents do not provide enough information to answer this clearly.",
            "sources": [],
            "status": "no_context",
        }

    prompt = f"""
You are an academic RAG assistant for university students.

Answer the student's question using ONLY the retrieved university context below.

Rules:
1. Do not use outside knowledge.
2. If the context does not contain enough information, say:
   "The available documents do not provide enough information to answer this clearly."
3. Do not invent course prerequisites, credits, grading rules, dates, salaries, professors, or policies.
4. Mention exact course codes, course names, years, or requirements only when they appear in the context.
5. Keep the answer concise and practical.
6. If the retrieved context comes from a flattened table, do not confidently reconstruct semester-by-semester order unless the order is clearly shown.
7. For year-by-year or semester-by-semester questions, say that the extracted table format may limit exact ordering.
8. If the retrieved context does not directly answer the question, do not include a "Sources used" section.
9. At the end, include only a short "Sources used" section like: "Sources used: Source 1, Source 2". Do not include URLs in the answer because the application displays source links separately.

Original student question:
{question}

Search-improved question:
{normalized_question}

Retrieved university context:
{context}

Final answer:
"""

    client = genai.Client(api_key=GEMINI_API_KEY)

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

        answer_text = response.text or ""

        insufficient_phrases = [
            "do not provide enough information",
            "does not provide enough information",
            "not provide enough information",
            "available documents do not",
            "context does not contain enough information",
        ]

        is_insufficient = any(
            phrase.lower() in answer_text.lower()
            for phrase in insufficient_phrases
        )

        if is_insufficient:
            return {
                "question": question,
                "answer": "The available documents do not provide enough information to answer this clearly.",
                "sources": [],
                "status": "no_context",
            }

        return {
            "question": question,
            "answer": answer_text,
            "sources": sources,
            "status": "success",
        }

    except ServerError as error:
        return {
            "question": question,
            "answer": (
                "The relevant university sources were retrieved successfully, "
                "but the Gemini model is temporarily unavailable or overloaded. "
                "Please try again in a few minutes."
            ),
            "sources": sources,
            "status": "llm_unavailable",
            "error": str(error),
        }

    except ClientError as error:
        return {
            "question": question,
            "answer": (
                "The relevant university sources were retrieved successfully, "
                "but there is a Gemini API/client issue. Check the model name or API key."
            ),
            "sources": sources,
            "status": "llm_client_error",
            "error": str(error),
        }

    except Exception as error:
        return {
            "question": question,
            "answer": (
                "The relevant university sources were retrieved successfully, "
                "but an unexpected error happened while generating the answer."
            ),
            "sources": sources,
            "status": "unexpected_error",
            "error": str(error),
        }


def print_rag_answer(question: str):
    """
    Print the final RAG answer in the terminal.
    """
    result = generate_answer(question)

    print("\n" + "=" * 80)
    print("QUESTION")
    print("=" * 80)
    print(result["question"])

    print("\n" + "=" * 80)
    print("STATUS")
    print("=" * 80)
    print(result.get("status", "unknown"))

    print("\n" + "=" * 80)
    print("ANSWER")
    print("=" * 80)
    print(result["answer"])

    print("\n" + "=" * 80)
    print("SOURCES")
    print("=" * 80)

    if not result["sources"]:
        print("No strong sources found.")
        return

    for source in result["sources"]:
        print(f"\nSource {source['source_number']}")
        print(f"Title: {source['title']}")
        print(f"Type: {source['document_type']}")
        print(f"Department: {source['department']}")
        print(f"University: {source['university']}")
        print(f"URL: {source['url']}")
        print(f"Distance: {source['distance']}")


if __name__ == "__main__":
    test_question = "What courses are included in the computer science four-year plan?"
    print_rag_answer(test_question)