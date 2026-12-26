# AI Document QA — RAG Assistant

An AI-powered Retrieval-Augmented Generation (RAG) application that lets users upload documents and ask grounded questions about their content.

## Features
- PDF, TXT and Markdown document support
- Semantic search with Sentence Transformers
- ChromaDB vector storage
- Groq-powered question answering
- Retrieved source passages with filename and page metadata
- Zero-shot, few-shot and role-based prompt modes
- Prompt comparison endpoint
- FastAPI web interface

## Tech stack
- **Backend:** Python, FastAPI, Uvicorn
- **Embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **Vector database:** ChromaDB
- **LLM:** Groq API
- **Document parsing:** pypdf

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key
```

Start the app:
```bash
uvicorn main:app --reload
```
Open http://127.0.0.1:8000.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Web application |
| POST | `/upload` | Upload PDF, TXT or Markdown files |
| POST | `/ask` | Ask a question against indexed documents |
| POST | `/compare` | Compare prompt modes |
| GET | `/stats` | View collection statistics |
| DELETE | `/clear` | Clear indexed documents |

## How RAG works
```text
Document upload -> Text extraction -> Chunking
-> Sentence Transformer embeddings -> ChromaDB
-> Similarity retrieval -> Groq LLM -> Answer with sources
```

## Deploy to Google Cloud Run

The repository includes a `Dockerfile` and `.dockerignore` for container deployment.

### 1. Prepare Google Cloud
1. Create or select a Google Cloud project.
2. Enable billing (Cloud Run has a monthly free tier; usage beyond it can be billed).
3. Enable the Cloud Run, Cloud Build and Artifact Registry APIs.
4. Create a Secret Manager secret named `groq-api-key` containing your Groq API key.
5. Grant the Cloud Run service identity the Secret Manager Secret Accessor role for that secret.

### 2. Deploy from Google Cloud Shell
Clone this repository in Cloud Shell, then run:
```bash
gcloud config set project YOUR_PROJECT_ID

gcloud run deploy ai-document-qa-rag \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 4Gi \
  --cpu 2 \
  --timeout 300 \
  --concurrency 1 \
  --max-instances 1 \
  --set-secrets GROQ_API_KEY=groq-api-key:latest
```
Replace `YOUR_PROJECT_ID` with your Google Cloud project ID. Follow any prompts to enable required APIs and authorize deployment.

### Important storage limitation
This demo stores ChromaDB data and uploaded files on the container's local filesystem. Cloud Run's container filesystem is disposable: uploaded documents and the local ChromaDB index are **not durable** across instance replacement or scale-to-zero. Treat this deployment as a demo and upload documents again after a fresh instance starts.

For production, move uploads to durable object storage and use a persistent/managed vector database. Never commit API keys to source control.

## License
Add a license file if you intend to distribute this project under a specific open-source license.
