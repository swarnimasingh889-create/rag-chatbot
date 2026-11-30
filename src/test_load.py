from pathlib import Path
from pypdf import PdfReader

for pdf in sorted(Path("data").glob("*.pdf")):
    reader = PdfReader(pdf)
    pages = len(reader.pages)
    total_chars = sum(len(p.extract_text() or "") for p in reader.pages)
    page2 = " ".join((reader.pages[1].extract_text() or "")[:80].split()) if pages > 1 else ""
    print(f"{pdf.name} | {pages} pages | {total_chars} chars | page 2: {page2}")