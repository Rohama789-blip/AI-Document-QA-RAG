# 🤖 AI Document QA — RAG Assistant

An AI-powered **Retrieval-Augmented Generation (RAG)** application that allows users to upload documents and ask questions based on their content.

## ✨ Features

- 📄 PDF, TXT & Markdown document support
- 🔍 Semantic document searchgit status
- 🧠 Sentence Transformer embeddings
- 🗄️ ChromaDB vector database
- ⚡ Groq-powered AI responses
- 📚 Retrieved source display
- 🎯 Multiple prompt modes
- 🌐 FastAPI web interface

## 🛠️ Tech Stack

**Backend:** Python, FastAPI  
**AI:** Groq, Sentence Transformers  
**Database:** ChromaDB  
**Frontend:** HTML, CSS, JavaScript

## 🚀 Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

## 📖 How It Works

```text
Document Upload
      ↓
Text Extraction
      ↓
Text Chunking
      ↓
Embeddings
      ↓
ChromaDB
      ↓
User Question
      ↓
Semantic Search
      ↓
Groq LLM
      ↓
AI Answer + Sources
```

## 📌 Usage

1. Upload a document.
2. Wait for the document to be indexed.
3. Enter your question.
4. Select a prompt mode.
5. Get an AI-generated answer with relevant sources.

