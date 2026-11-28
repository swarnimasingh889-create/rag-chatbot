from pathlib import Path
from pypdf import PdfReader

for pdf in Path("data").glob("*.pdf"):
    reader = PdfReader(pdf)
    print(f"{pdf.name}: {len(reader.pages)} pages")
    print(reader.pages[0].extract_text()[:300])
    print("-" * 40)