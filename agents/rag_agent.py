import os
from .llm_client import call_llm
from .document_loader import save_uploaded_file, load_uploaded_documents, allowed_file


DOCUMENT_UPLOAD_DIR = os.getenv(
    "DOCUMENT_UPLOAD_DIR",
    os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "instance", "uploads")
)


def upload_document(uploaded_file):
    if not uploaded_file or uploaded_file.filename == "":
        raise RuntimeError("No file selected for upload.")

    return save_uploaded_file(uploaded_file, DOCUMENT_UPLOAD_DIR)


def get_uploaded_documents():
    return load_uploaded_documents(DOCUMENT_UPLOAD_DIR)


def _rank_documents(query, documents, top_k=3):
    query_tokens = [token.lower() for token in query.split() if token.strip()]
    scores = []

    for name, text in documents:
        text_lower = text.lower()
        score = sum(text_lower.count(token) for token in query_tokens)
        scores.append((score, name, text))

    scores.sort(reverse=True)
    return [item for item in scores if item[0] > 0][:top_k]


def answer_document_query(query, provider=None):
    documents = get_uploaded_documents()
    if not documents:
        return "No documents uploaded yet. Please upload SOPs, project docs, or PDFs first."

    ranked = _rank_documents(query, documents)
    if not ranked:
        return "No relevant content found in uploaded documents. Try a broader query."

    retrieved_text = "\n\n".join(
        [f"Document: {name}\n{text}" for _, name, text in ranked]
    )

    prompt = f"""
You are an AI assistant with access to company project documents and standard operating procedures.

User Question:
{query}

Relevant Documents:
{retrieved_text}

Answer the user question using the uploaded documents. If the answer is not contained in the documents, be honest and say you could not find a direct answer.
"""

    return call_llm(
        prompt,
        provider=provider,
        temperature=0.3,
        max_tokens=800
    )
