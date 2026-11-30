import re
from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

HEADERS = (
    "FUNDAMENTALS OF PHYSICAL GEOGRAPHY|GEOGRAPHY AS A DISCIPLINE|"
    "THE ORIGIN AND EVOLUTION OF THE EARTH|INTERIOR OF THE EARTH|"
    "DISTRIBUTION OF OCEANS AND CONTINENTS"
)

# a running header sits alone on the first line of a page: "TITLE IN CAPITALS 49"
HEADER_LINE = re.compile(r"^[ \t]*[A-Z][A-Z ,&'\-]{4,}?[ \t]*\d{1,3}[ \t]*(?:\n|$)")

def clean(text):
    text = HEADER_LINE.sub("", text, count=1)
    text = re.sub(r"Reprint 20\d\d-\d\d", "", text)
    text = re.sub(r"(?m)^([A-Z])\n([a-z])", r"\1\2", text)           # "W\nhat" -> "What"
    text = re.sub(r"[\uf000-\uf8ff\u2022\u25cf]", " ", text)          # bullet glyphs
    text = re.sub(r"([A-Za-z])\1{3,}", r"\1", text)                   # EEEEE -> E
    text = re.sub(r"(.{2,}?)\1{2,}", r"\1", text, flags=re.S)         # headings drawn several times
    text = re.sub(r"\s+", " ", text)                                  # collapse BEFORE removing headers
    text = re.sub(rf"({HEADERS})\s*\d*", " ", text)                   # headers split across lines now match
    text = re.sub(r"\bCHAPTER\b", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_chunks(data_dir="data"):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", ". ", " ", ""],
        keep_separator="end",
    )
    chunks = []
    for pdf in sorted(Path(data_dir).glob("*.pdf")):
        reader = PdfReader(pdf)
        for page_num, page in enumerate(reader.pages, start=1):
            text = clean(page.extract_text() or "")
            reached_exercises = "EXERCISES" in text
            if reached_exercises:
                text = text.split("EXERCISES")[0]
            if len(text) >= 250:
                for piece in splitter.split_text(text):
                    piece = piece.strip()
                    if piece:
                        chunks.append({"text": piece, "source": pdf.name, "page": page_num})
            if reached_exercises:
                break
    return chunks


if __name__ == "__main__":
    chunks = load_chunks()
    print(f"Total chunks: {len(chunks)}")
    with open("chunks_preview.txt", "w", encoding="utf-8") as f:
        for i, c in enumerate(chunks):
            f.write(f"--- chunk {i} | {c['source']} | page {c['page']} ---\n{c['text']}\n\n")
    print("Wrote chunks_preview.txt")