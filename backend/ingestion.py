from pathlib import Path
import shutil
import uuid

from fastapi import UploadFile

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from .config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    UPLOAD_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


# ==========================================================
# ChromaDB Setup
# ==========================================================

_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

_collection = _client.get_or_create_collection(
    COLLECTION_NAME
)


# ==========================================================
# Embedding Model
# ==========================================================

_embedder = SentenceTransformer(
    EMBEDDING_MODEL
)


# ==========================================================
# Supported Files
# ==========================================================

SUPPORTED = {
    ".pdf",
    ".txt",
    ".md"
}


# ==========================================================
# Read File
# ==========================================================

def _read_file(path: Path):

    if path.suffix.lower() == ".pdf":

        reader = PdfReader(str(path))

        pages = []

        for page_no, page in enumerate(
            reader.pages,
            start=1
        ):

            text = page.extract_text() or ""

            pages.append(
                (
                    page_no,
                    text
                )
            )

        return pages

    # TXT / Markdown
    return [
        (
            1,
            path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        )
    ]


# ==========================================================
# Create Text Chunks
# ==========================================================

def _chunks(
    text,
    size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    text = " ".join(
        text.split()
    )

    if not text:
        return []

    chunks = []

    start = 0

    while start < len(text):

        end = min(
            start + size,
            len(text)
        )

        piece = text[
            start:end
        ].strip()

        if piece:
            chunks.append(piece)

        if end >= len(text):
            break

        start = max(
            0,
            end - overlap
        )

    return chunks


# ==========================================================
# Ingest Uploaded Files
# ==========================================================

async def ingest_uploaded_files(
    files: list[UploadFile]
):

    added = []
    rejected = []

    documents = []
    metadatas = []
    ids = []

    # Make sure upload directory exists
    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # ------------------------------------------------------
    # Process every uploaded file
    # ------------------------------------------------------

    for upload in files:

        if not upload.filename:
            continue

        original_name = upload.filename

        ext = Path(
            original_name
        ).suffix.lower()

        # Check file type
        if ext not in SUPPORTED:

            rejected.append({
                "filename": original_name,
                "reason":
                    "Only PDF, TXT and Markdown files are supported."
            })

            continue

        # Safe filename
        safe_name = Path(
            original_name
        ).name

        target = (
            UPLOAD_DIR /
            safe_name
        )

        # --------------------------------------------------
        # Save uploaded file
        # --------------------------------------------------

        with target.open("wb") as f:

            shutil.copyfileobj(
                upload.file,
                f
            )

        # --------------------------------------------------
        # Extract text
        # --------------------------------------------------

        try:

            pages = _read_file(
                target
            )

        except Exception as e:

            rejected.append({
                "filename": safe_name,
                "reason":
                    f"Could not read file: {str(e)}"
            })

            continue

        # --------------------------------------------------
        # Create chunks
        # --------------------------------------------------

        file_chunk_count = 0

        for page_no, text in pages:

            chunks = _chunks(
                text
            )

            for chunk_index, chunk in enumerate(
                chunks
            ):

                documents.append(
                    chunk
                )

                metadatas.append({
                    "source": safe_name,
                    "page": page_no,
                    "chunk": chunk_index
                })

                ids.append(
                    str(uuid.uuid4())
                )

                file_chunk_count += 1

        # --------------------------------------------------
        # Track uploaded document
        # --------------------------------------------------

        if file_chunk_count > 0:

            added.append({
                "filename": safe_name,
                "chunks": file_chunk_count
            })

        else:

            rejected.append({
                "filename": safe_name,
                "reason":
                    "No readable text was found in this file."
            })

    # ======================================================
    # Create Embeddings and Store in ChromaDB
    # ======================================================

    if documents:

        embeddings = _embedder.encode(
            documents,
            normalize_embeddings=True,
            show_progress_bar=True
        ).tolist()

        _collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    # ======================================================
    # Return Result
    # ======================================================

    return {
        "message":
            f"Added {len(added)} document(s) successfully.",

        "added":
            added,

        "rejected":
            rejected,

        "stats":
            collection_stats()
    }


# ==========================================================
# Clear Collection
# ==========================================================

def clear_collection():

    global _collection

    try:

        _client.delete_collection(
            COLLECTION_NAME
        )

    except Exception:
        pass

    _collection = _client.get_or_create_collection(
        COLLECTION_NAME
    )


# ==========================================================
# Collection Statistics
# ==========================================================

def collection_stats():

    return {
        "chunks":
            _collection.count()
    }
def test_sample_text():
    text = """
    Retrieval-Augmented Generation combines retrieval with language generation.
    A RAG system first searches a knowledge collection for relevant passages
    and then provides those passages to a language model as context.

    A typical RAG pipeline includes document ingestion, text splitting,
    embedding generation, vector storage, semantic retrieval, context
    construction, and response generation.
    """

    chunks = _chunks(text)

    print("\n========== CHUNK TEST ==========")
    print("Total chunks:", len(chunks))

    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i}:")
        print(chunk)

    print("================================\n")

    return chunks