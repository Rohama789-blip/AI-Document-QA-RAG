import asyncio
from pathlib import Path
from types import SimpleNamespace

import gradio as gr

from backend.ingestion import (
    ingest_uploaded_files,
    clear_collection,
    collection_stats,
)
from backend.rag import retrieve_chunks
from backend.llm import answer_question, compare_prompts, PROMPT_MODES


def upload_documents(file_paths):
    if not file_paths:
        return "Please select at least one PDF, TXT, or Markdown file.", f"Stored chunks: {collection_stats()['chunks']}"

    opened_files = []
    try:
        for file_path in file_paths:
            path = Path(file_path)
            opened_files.append(
                SimpleNamespace(filename=path.name, file=path.open("rb"))
            )

        result = asyncio.run(ingest_uploaded_files(opened_files))
        details = [result["message"]]
        for item in result["added"]:
            details.append(f"✓ {item['filename']} — {item['chunks']} chunks")
        for item in result["rejected"]:
            details.append(f"⚠ {item['filename']} — {item['reason']}")
        return "\n".join(details), f"Stored chunks: {result['stats']['chunks']}"
    except Exception as exc:
        return f"Upload failed: {exc}", f"Stored chunks: {collection_stats()['chunks']}"
    finally:
        for item in opened_files:
            try:
                item.file.close()
            except Exception:
                pass


def ask_document(question, prompt_mode):
    if not question or not question.strip():
        return "Please enter a question.", ""

    try:
        chunks = retrieve_chunks(question.strip(), top_k=3)
        if not chunks:
            return "No relevant documents found. Please upload documents first.", ""

        answer = answer_question(question.strip(), chunks, mode=prompt_mode)
        sources = "\n\n".join(
            f"**{i}. {chunk['source']}** — page {chunk['page']} "
            f"(similarity: {chunk['similarity']})\n\n{chunk['text']}"
            for i, chunk in enumerate(chunks, start=1)
        )
        return answer, sources
    except Exception as exc:
        return f"Question answering failed: {exc}", ""


def compare_answers(question):
    if not question or not question.strip():
        return "Please enter a question."

    try:
        chunks = retrieve_chunks(question.strip(), top_k=3)
        if not chunks:
            return "No relevant documents found. Please upload documents first."

        results = compare_prompts(question.strip(), chunks)
        return "\n\n---\n\n".join(
            f"### {item['mode']}\n{item['answer']}" for item in results
        )
    except Exception as exc:
        return f"Comparison failed: {exc}"


def clear_knowledge_base():
    try:
        clear_collection()
        return "Knowledge base cleared.", "Stored chunks: 0"
    except Exception as exc:
        return f"Could not clear knowledge base: {exc}", f"Stored chunks: {collection_stats()['chunks']}"


with gr.Blocks(title="AI Document QA — RAG") as demo:
    gr.Markdown(
        "# 📚 AI Document Question Answering\n"
        "Upload PDF, TXT, or Markdown documents and ask questions grounded in their content."
    )

    with gr.Tab("Upload documents"):
        files = gr.File(
            label="Choose documents",
            file_count="multiple",
            file_types=[".pdf", ".txt", ".md"],
            type="filepath",
        )
        upload_button = gr.Button("Upload and process", variant="primary")
        upload_result = gr.Textbox(label="Processing result", lines=6)
        stats = gr.Textbox(
            label="Knowledge base",
            value=f"Stored chunks: {collection_stats()['chunks']}",
            interactive=False,
        )
        upload_button.click(upload_documents, inputs=files, outputs=[upload_result, stats])

    with gr.Tab("Ask questions"):
        question = gr.Textbox(
            label="Your question",
            placeholder="Ask something about your uploaded documents...",
            lines=2,
        )
        prompt_mode = gr.Dropdown(
            choices=[("Role-based", "role"), ("Zero-shot", "zero-shot"), ("Few-shot", "few-shot")],
            value="role",
            label="Prompt style",
        )
        ask_button = gr.Button("Get answer", variant="primary")
        answer = gr.Markdown(label="Answer")
        sources = gr.Markdown(label="Retrieved sources")
        ask_button.click(ask_document, inputs=[question, prompt_mode], outputs=[answer, sources])

    with gr.Tab("Compare prompt styles"):
        compare_question = gr.Textbox(
            label="Question to compare",
            placeholder="Enter a question to compare all three prompt styles...",
            lines=2,
        )
        compare_button = gr.Button("Compare answers", variant="primary")
        comparison = gr.Markdown()
        compare_button.click(compare_answers, inputs=compare_question, outputs=comparison)

    with gr.Tab("Manage knowledge base"):
        gr.Markdown("Clear all indexed document chunks from the current Space instance.")
        clear_button = gr.Button("Clear knowledge base", variant="stop")
        clear_result = gr.Textbox(label="Result")
        clear_stats = gr.Textbox(label="Knowledge base", interactive=False)
        clear_button.click(clear_knowledge_base, outputs=[clear_result, clear_stats])

    gr.Markdown(
        "---\n"
        "Built with Sentence Transformers, ChromaDB, Groq, and Gradio. "
        "Add your **GROQ_API_KEY** in the Space Settings → Variables and secrets."
    )


if __name__ == "__main__":
    demo.launch()
