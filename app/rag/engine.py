"""RAG engine interface.

This module is the single seam between the web service and the retrieval/
generation logic. Right now the internals are placeholders; the real
implementation (hybrid BM25 + all-MiniLM-L6-v2 retrieval over Qdrant Cloud,
answered by Llama 3.3-70B) will be dropped in behind these exact function
signatures, so the endpoints never need to change.
"""

from __future__ import annotations

from typing import Any


def ingest_document(file_path: str, document_id: str, user_id: str) -> None:
    """Embed a document and index it, scoped to the owning user.

    STUB: the real version chunks the PDF, computes embeddings, and upserts
    them into the user's Qdrant namespace. For now it does nothing.
    """
    return None


def answer_question(
    question: str, user_id: str, documents: list[Any]
) -> dict[str, Any]:
    """Answer a question strictly from the user's ready documents.

    STUB: returns a placeholder answer plus a placeholder citation so the rest
    of the pipeline (logging, history, API responses) can be built and tested.
    """
    if not documents:
        return {
            "answer": (
                "You have no processed documents yet, so there is nothing to "
                "answer from. Upload a PDF first."
            ),
            "sources": [],
        }

    first = documents[0]
    return {
        "answer": (
            f"[placeholder answer] The real RAG engine will generate this from "
            f"your documents. Your question was: {question!r}"
        ),
        "sources": [
            {"document_id": str(first.id), "filename": first.filename, "page": 1}
        ],
    }
