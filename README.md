---
title: AI Document QA RAG
emoji: 📚
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# 🤖 AI Document QA — RAG Assistant

An AI-powered **Retrieval-Augmented Generation (RAG)** application that allows users to upload documents and ask questions based on their content.

## ✨ Features

- 📄 PDF, TXT & Markdown document support
- 🔍 Semantic document search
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

Open `http://127.0.0.1:8000`.

## ☁️ Deploy on Hugging Face Spaces

This repository is configured for a Docker-based Hugging Face Space. The app listens on port `7860`.

Add your `GROQ_API_KEY` in the Space settings under **Settings → Variables and secrets**. Do not commit API keys to this repository.

**Storage note:** the default local ChromaDB and upload directories are temporary on free Space hardware and may reset when the Space restarts. Use persistent storage for documents you need to keep.

## 📖 How It Works

```text
Document Upload → Text Extraction → Chunking → Embeddings → ChromaDB
User Question → Semantic Search → Groq LLM → Answer + Sources
```

## 📌 Usage

1. Upload a document.
2. Wait for the document to be indexed.
3. Enter your question.
4. Select a prompt mode.
5. Get an AI-generated answer with relevant sources.
