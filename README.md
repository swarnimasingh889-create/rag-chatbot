# NCERT Geography RAG Assistant

A retrieval-augmented question-answering app for NCERT Class 11 *Fundamentals of Physical Geography*. It answers only from the textbook, cites the page it used, and refuses questions the book does not cover.


![Demo: a cited answer and a refusal](docs/demo.gif)

## How it works

1. **Ingest:** extract text from the chapter PDFs, clean headers and layout noise, split into ~800-character chunks with 150 characters of overlap (page number kept as metadata).
2. **Index:** embed each chunk with `all-MiniLM-L6-v2` (sentence-transformers) and store the vectors in ChromaDB.
3. **Retrieve:** embed the question and fetch the 4 nearest chunks. If even the best match is far away, return "not found" without calling the LLM.
4. **Generate:** send the chunks to `openai/gpt-oss-120b` (via Groq) with a prompt that restricts the answer to the passages and requires `[n]` citations.
5. **Serve:** FastAPI backend with a single-page web UI that shows the answer and the retrieved passages.

 **Stack:** Python 3.12, sentence-transformers, ChromaDB, Groq (`openai/gpt-oss-120b`), FastAPI, vanilla JS front end.

## Results

Evaluated on small hand-built sets, so treat these as indicative.

| Test | Result |
|---|---|
| Retrieval over 8 chapters (42 questions): correct page in top 1 / 3 / 5 | 81% / 90% / 98% |
| Retrieval, mean reciprocal rank | 0.87 |
| Refuses out-of-scope questions (17 questions, 3 runs) | 16 to 17 / 17 |
| Answers in-scope questions (19 questions, 3 runs) | 19 / 19 |
Run them yourself: `python src/evaluate.py` and `python src/refusal_eval.py`.

## Known limitations

- The PDFs have sidebars and figure captions, so some chunks contain interrupted sentences or stray text.
- Test sets are small and hand-labelled. Two retrieval labels and one refusal label were corrected after inspecting the system's output, and the answer prompt was tightened after a failure, so scores may be slightly optimistic.
- Retrieval is scored at page level, which is lenient: the right page does not guarantee the right passage.
- The model can mistake a different sense of a word for the topic asked (for example "currents" in the mantle versus ocean currents). Prompt rules reduce this but do not remove it, so check claims against the cited passage.
- Answers that combine several chapters (such as "describe the structure of the earth") are the weakest case for retrieval.
- Single-turn only, covering chapters 1 to 8 only.
- No hosted demo: NCERT textbooks are copyrighted and may not be republished, so the PDFs are not in this repo and the app runs locally.
- Results vary slightly between runs because the LLM is sampled; the stricter answer prompt occasionally refuses questions whose answer is spread over several passages.
- One out-of-scope question ("How are ocean currents formed?") was wrongly answered in one of three runs, using a passage about convection currents in the mantle. Prompt rules reduce but do not eliminate this; a verification step is the planned fix.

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
