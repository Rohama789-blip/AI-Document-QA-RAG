# DocuMind — AI Document QA (RAG)

A document intelligence workspace that lets users upload PDF, TXT and Markdown files, retrieve semantically relevant passages, and ask questions grounded in their own content.

## Capabilities

- **Multi-format ingestion:** PDF, TXT and Markdown uploads, including multiple files in one batch.
- **Semantic retrieval:** Sentence Transformer embeddings with ChromaDB vector storage.
- **Grounded question answering:** Groq-powered responses generated from retrieved document chunks.
- **Evidence inspection:** View source filename, page, chunk, distance and retrieval similarity metadata.
- **Prompt strategy evaluation:** Compare zero-shot, few-shot and role-based prompting against the same question.
- **Knowledge-base controls:** View indexed chunk counts, refresh index stats and clear the local knowledge base.
- **Responsive workspace:** Premium dark interface with drag-and-drop upload, mobile layout and accessible status feedback.

## Screenshots

### Main workspace

![DocuMind main workspace](docs/screenshots/documind-workspace.webp)

### Evidence, index controls and prompt evaluation

![DocuMind evidence and prompt evaluation](docs/screenshots/documind-evidence-and-evaluation.webp)

> Screenshots are stored in `docs/screenshots/` so the README stays portable and renders correctly on GitHub.

## Architecture

```text
PDF / TXT / Markdown
        |
        v
Text extraction (pypdf / text reader)
        |
        v
Chunking with configurable overlap
        |
        v
Sentence Transformer embeddings
        |
        v
ChromaDB persistent vector collection
        |
User question --> Query embedding
        |              |
        +------> Semantic retrieval (Top-K)
                       |
                       v
              Retrieved source context
                       |
                       v
                 Groq LLM
                       |
                       v
              Answer + evidence trace
```

## Technology

| Layer | Technology |
|---|---|
| API and server rendering | FastAPI, Uvicorn, Jinja2 |
| Document parsing | pypdf, Python |
| Embeddings | Sentence Transformers |
| Vector database | ChromaDB |
| LLM inference | Groq API |
| Frontend | HTML, CSS, JavaScript |

## Run locally

**1. Create and activate a virtual environment**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Configure environment variables**

Copy `.env.example` to `.env` and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHUNK_SIZE=900
CHUNK_OVERLAP=150
TOP_K=3
COLLECTION_NAME=document_knowledge
CHROMA_DIR=chroma_db
UPLOAD_DIR=data/uploads
```

Never commit your real `.env` file or API key.

**4. Start the application**

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000.

## API routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Document QA workspace |
| POST | `/upload` | Index uploaded files (multipart field: `files`) |
| POST | `/ask?question=...` | Answer using retrieved context |
| POST | `/compare?question=...` | Compare all three prompt strategies |
| GET | `/stats` | Return indexed chunk count |
| DELETE | `/clear` | Clear indexed chunks and uploaded files |
| GET | `/health` | Basic service health response |

## Notes and limitations

- The vector database and uploaded files are stored locally in the configured directories.
- The health endpoint confirms that the API process is responding; it does not independently verify external Groq connectivity.
- Retrieval similarity is a ranking signal, not a calibrated probability or guarantee of answer correctness.
- Answers depend on the quality and extractability of the uploaded documents. Scanned PDFs may require OCR, which is not currently included.
- Prompt comparison makes three separate LLM requests and therefore uses more API quota than a single question.
- This project is a document QA prototype; it does not provide user authentication or multi-tenant data isolation.

## Project structure

```text
.
├── backend/
│   ├── config.py
│   ├── ingestion.py
│   ├── llm.py
│   └── rag.py
├── data/
│   └── uploads/
├── static/
│   ├── script.js
│   └── style.css
├── templates/
│   └── index.html
├── main.py
├── requirements.txt
└── .env.example
```
