import json
import re
from pathlib import Path
from typing import List, Dict, Any

import requests
from bs4 import BeautifulSoup


PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = Path(__file__).resolve().parents[2]

SOURCES_FILE = BACKEND_ROOT / "app" / "data" / "sources.json"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def clean_text(text: str) -> str:
    """
    Clean extracted webpage text while keeping useful academic information.
    """
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def remove_common_website_noise(text: str) -> str:
    """
    Remove repeated website navigation/contact sections.
    This is simple rule-based cleaning for our first dataset.
    """

    # Cut off common footer/contact sections
    cut_markers = [
        "Contact Us Department of Computer Science",
        "FACULTY & STAFF DIRECTORY",
        "Office/Delivery Address",
        "USPS Mailing Address",
        "Find Us on the Map"
    ]

    for marker in cut_markers:
        if marker in text:
            text = text.split(marker)[0]

    # For the course descriptions page, start from the real page heading
    if "COURSE DESCRIPTIONS & SCHEDULE" in text:
        text = text[text.find("COURSE DESCRIPTIONS & SCHEDULE"):]

    # For the four-year plan page, start from the real page heading
    if "B.S. IN COMPUTER SCIENCE FOUR-YEAR PLAN OF STUDY" in text:
        text = text[text.find("B.S. IN COMPUTER SCIENCE FOUR-YEAR PLAN OF STUDY"):]

    # For university policies page
    if "University Policies" in text:
        text = text[text.find("University Policies"):]

    return clean_text(text)


def load_sources() -> List[Dict[str, Any]]:
    """
    Load the public source list from sources.json.
    """
    with open(SOURCES_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def extract_text_from_webpage(url: str) -> str:
    """
    Download a webpage and extract readable text.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 AcademicRAGAssistant/1.0"
    }

    response = requests.get(url, headers=headers, timeout=(10, 90))
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content tags
    for tag in soup([
        "script",
        "style",
        "noscript",
        "nav",
        "header",
        "footer",
        "aside",
        "form"
    ]):
        tag.decompose()

    # Prefer article/main content
    main_content = soup.find("article") or soup.find("main")

    if main_content:
        text = main_content.get_text(separator=" ")
    else:
        text = soup.get_text(separator=" ")

    text = clean_text(text)
    text = remove_common_website_noise(text)

    return text


def save_processed_document(source: Dict[str, Any], text: str) -> Path:
    """
    Save extracted text as a JSON file with metadata.
    """
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_data = {
        "id": source["id"],
        "title": source["title"],
        "url": source["url"],
        "source_type": source["source_type"],
        "document_type": source["document_type"],
        "university": source["university"],
        "department": source["department"],
        "status": source["status"],
        "text": text
    }

    output_path = PROCESSED_DIR / f"{source['id']}.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(output_data, file, ensure_ascii=False, indent=2)

    return output_path


def process_all_sources() -> None:
    """
    Process all public sources from sources.json.
    If one source fails, continue with the next one.
    """
    sources = load_sources()

    print(f"Found {len(sources)} sources.")

    successful = 0
    failed = 0

    for source in sources:
        print(f"\nProcessing: {source['title']}")
        print(f"URL: {source['url']}")

        try:
            if source["source_type"] == "webpage":
                text = extract_text_from_webpage(source["url"])
                output_path = save_processed_document(source, text)

                print(f"Extracted characters: {len(text)}")
                print(f"Preview: {text[:300]}")
                print(f"Saved to: {output_path}")

                successful += 1
            else:
                print(f"Skipped unsupported source type: {source['source_type']}")

        except Exception as error:
            print(f"FAILED to process: {source['title']}")
            print(f"Reason: {error}")
            failed += 1
            continue

    print("\nProcessing finished.")
    print(f"Successful sources: {successful}")
    print(f"Failed sources: {failed}")


if __name__ == "__main__":
    process_all_sources()