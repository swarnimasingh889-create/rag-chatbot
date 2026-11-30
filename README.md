# NCERT Geography RAG Assistant

A retrieval-augmented question-answering app for NCERT Class 11 *Fundamentals of Physical Geography*. It answers only from the textbook, cites the page it used, and refuses questions the book does not cover.

<p align="center">
  <img src="docs/screenshot-answer.png" alt="Answer with page citations" width="85%">
</p>
<p align="center">
  <img src="docs/screenshot-refusal.png" alt="Refusal of an out-of-scope question" width="85%">
</p>
<p align="center"><em>Top: a cited answer. Bottom: an out-of-scope question is refused.</em></p>

## How it works

1. **Ingest:** extract text from the chapter PDFs, clean headers and layout noise, split into ~800-character chunks with 150 characters of overlap (page number kept as metadata).
2. **Index:** embed each chunk with `all-MiniLM-L6-v2` (sentence-transformers) and store the vectors in ChromaDB.
3. **Retrieve:** embed the question and fetch the 4 nearest chunks. If even the best match is far away, return "not found" without calling the LLM.
4. **Generate:** send the chunks to `openai/gpt-oss-120b` (via Groq) with a prompt that restricts the answer to the passages and requires `[n]` citations.
5. **Serve:** FastAPI backend with a single-page web UI that shows the answer and the retrieved passages.

 **Stack:** Python 3.12, sentence-transformers, ChromaDB, Groq (`openai/gpt-oss-120b`), FastAPI, vanilla JS front end.

## Results

Evaluated on a small hand-built set. Treat these as indicative, not as a benchmark.

| Test | Result |
|---|---|
| Retrieval, correct page in top 1 / 3 / 5 (30 questions) | 83% / 90% / 97% |
| Retrieval, mean reciprocal rank | 0.88 |
| Refuses out-of-scope questions (15 questions) | 15 / 15 |
| Answers in-scope questions (10 questions) | 10 / 10 |

Run them yourself: `python src/evaluate.py` and `python src/refusal_eval.py`.

## Known limitations

- The PDFs have sidebars and figure captions, so some chunks contain interrupted sentences or stray text.
- The test sets are small, and most in-scope questions were written from the text, so they are easier than real student questions.
- Retrieval is scored at page level, which is lenient: the right page does not guarantee the right passage.
- The distance cut-off cannot separate "geography but not in these chapters" from valid questions. The prompt handles those cases.
- Single-turn only, with no conversation memory.

## Run it locally

```bash
git clone https://github.com/swarnimasingh889-create/rag-chatbot.git
cd rag-chatbot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Requires Python 3.12.

```bash
python -m venv venv
venv\Scripts\activate            # Windows
pip install -r requirements.txt
```

1. Download the chapter PDFs yourself from ncert.nic.in and place them in `data/`. They are not included in this repo.
2. Create a `.env` file with a free Groq API key:
   ```
   GROQ_API_KEY=your-key
   GROQ_MODEL=openai/gpt-oss-120b
   ```
3. Build the index and start the app:
   ```bash
   python src/build_index.py
   uvicorn app.main:app
   ```
4. Open http://127.0.0.1:8000

If you add chapters, add a line for each to `PAGE_OFFSET` in `src/rag.py` so citations show the printed textbook page.

## API

`POST /ask` with `{"question": "..."}` returns the answer and the retrieved passages. Interactive docs are at `/docs` when the server is running.

## Project layout

```
src/   ingest.py, build_index.py, rag.py, evaluate.py, refusal_eval.py
app/   main.py (FastAPI), index.html (UI)
eval/  questions.json
```