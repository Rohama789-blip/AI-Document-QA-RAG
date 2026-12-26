import os
from groq import Groq
from .config import GROQ_MODEL

PROMPT_MODES = {
    "zero-shot": "Zero-shot",
    "few-shot": "Few-shot",
    "role": "Role-based"
}

def _client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
    return Groq(api_key=key)

def _context(chunks):
    return "\n\n".join(
        f"[Source: {c['source']} | Page: {c['page']} | Similarity: {c['similarity']}]\n{c['text']}"
        for c in chunks
    )

def _prompt(question, chunks, mode):
    context = _context(chunks)
    base = f"""Answer the user's question using ONLY the supplied document context.
If the answer is not supported by the context, say: "I don't have enough information in the uploaded documents."
Do not invent facts. Keep the answer clear and concise.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}
"""
    if mode == "zero-shot":
        return base

    if mode == "few-shot":
        return f"""You are answering questions from retrieved documents.

Example 1:
Question: What is the main topic of a document?
Answer: State the topic directly and support it with evidence from the retrieved text.

Example 2:
Question: Where is a fact found?
Answer: Give the fact and mention the source filename/page when available.

Example 3:
Question: Is something stated in the documents?
Answer: If it is not supported, clearly say it is not available in the provided documents.

{base}
"""

    return f"""You are a Technical Document Analyst and RAG research assistant.
Your job is to analyze retrieved document passages, answer only from those passages,
avoid hallucinations, and cite the relevant filename/page in your response.
Prefer short paragraphs or bullets when useful.

{base}
"""

def _call(prompt):
    response = _client().chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": "You are a precise document question-answering assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1,
        max_tokens=700
    )
    return response.choices[0].message.content.strip()

def answer_question(question, chunks, mode="role"):
    if mode not in PROMPT_MODES:
        raise ValueError(f"Unsupported prompt mode: {mode}")
    return _call(_prompt(question, chunks, mode))

def compare_prompts(question, chunks):
    results = []
    for key, label in PROMPT_MODES.items():
        try:
            answer = _call(_prompt(question, chunks, key))
        except Exception as e:
            answer = f"Error: {e}"
        results.append({"mode": label, "key": key, "answer": answer})
    return results
