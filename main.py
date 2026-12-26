import os

from fastapi import FastAPI, File, UploadFile, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from backend.ingestion import (
    ingest_uploaded_files,
    clear_collection,
    collection_stats
)

from backend.rag import retrieve_chunks

from backend.llm import (
    answer_question,
    compare_prompts,
    PROMPT_MODES
)


app = FastAPI(
    title="AI-Powered Document Question Answering System",
    description="RAG Document QA using ChromaDB, Sentence Transformers and Groq",
    version="1.0.0"
)


# =========================================================
# PATHS
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOAD_DIR = os.path.join(BASE_DIR, "data", "uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)


templates = Jinja2Templates(
    directory=TEMPLATE_DIR
)

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


# =========================================================
# HOME
# =========================================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "stats": collection_stats(),
            "prompt_modes": PROMPT_MODES
        }
    )


# =========================================================
# UPLOAD
# Accepts BOTH "file" and "files"
# =========================================================

@app.post("/upload")
async def upload_file(
    request: Request,
    file: UploadFile | None = File(default=None),
    files: list[UploadFile] | None = File(default=None)
):

    uploaded_files = []

    # JS usually sends "file"
    if file is not None:
        uploaded_files.append(file)

    # Older JS may send "files"
    if files:
        uploaded_files.extend(files)

    if not uploaded_files:
        return {
            "success": False,
            "message": "No file received.",
            "added": [],
            "rejected": [],
            "stats": collection_stats()
        }

    try:

        result = await ingest_uploaded_files(
            uploaded_files
        )

        return {
            "success": bool(result["added"]),
            "message": result["message"] if result["added"] else (
                "No documents were indexed. Check the rejected files below."
            ),
            "added": result["added"],
            "rejected": result["rejected"],
            "stats": result["stats"]
        }

    except Exception as e:

        print("UPLOAD ERROR:", repr(e))

        return {
            "success": False,
            "message": f"Upload error: {str(e)}",
            "added": [],
            "rejected": [],
            "stats": collection_stats()
        }


# =========================================================
# ASK
# =========================================================

@app.post("/ask")
async def ask_question(
    question: str,
    prompt_mode: str = "zero-shot"
):

    if not question.strip():
        return {
            "success": False,
            "message": "Please enter a question."
        }

    try:

        retrieved_chunks = retrieve_chunks(
            question,
            top_k=3
        )

        if not retrieved_chunks:

            return {
                "success": False,
                "message": (
                    "No relevant documents found. "
                    "Please upload documents first."
                )
            }

        answer = answer_question(
            question=question,
            retrieved_chunks=retrieved_chunks,
            prompt_mode=prompt_mode
        )

        return {
            "success": True,
            "question": question,
            "prompt_mode": prompt_mode,
            "answer": answer,
            "sources": retrieved_chunks
        }

    except Exception as e:

        print("ASK ERROR:", repr(e))

        return {
            "success": False,
            "message": f"Question answering error: {str(e)}"
        }


# =========================================================
# COMPARE
# =========================================================

@app.post("/compare")
async def compare_question(question: str):

    if not question.strip():

        return {
            "success": False,
            "message": "Please enter a question."
        }

    try:

        retrieved_chunks = retrieve_chunks(
            question,
            top_k=3
        )

        if not retrieved_chunks:

            return {
                "success": False,
                "message": (
                    "No relevant documents found. "
                    "Please upload documents first."
                )
            }

        results = compare_prompts(
            question=question,
            chunks=retrieved_chunks
        )

        return {
            "success": True,
            "question": question,
            "results": results,
            "sources": retrieved_chunks
        }

    except Exception as e:

        return {
            "success": False,
            "message": f"Comparison error: {str(e)}"
        }


# =========================================================
# STATS
# =========================================================

@app.get("/stats")
async def get_stats():

    return {
        "success": True,
        "stats": collection_stats()
    }


# =========================================================
# CLEAR
# =========================================================

@app.delete("/clear")
async def clear_documents():

    try:

        clear_collection()

        if os.path.exists(UPLOAD_DIR):

            for filename in os.listdir(UPLOAD_DIR):

                path = os.path.join(
                    UPLOAD_DIR,
                    filename
                )

                if os.path.isfile(path):
                    os.remove(path)

        return {
            "success": True,
            "message": "Knowledge base cleared.",
            "stats": {
                "chunks": 0
            }
        }

    except Exception as e:

        return {
            "success": False,
            "message": f"Clear error: {str(e)}"
        }


# =========================================================
# HEALTH
# =========================================================

@app.get("/health")
async def health():

    return {
        "status": "ok",
        "message": "AI Document QA API is running."
    }