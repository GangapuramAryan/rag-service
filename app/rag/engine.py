"""RAG engine — real implementation.

Ported from the original ResearchPaper QA project (hybrid BM25 +
all-MiniLM-L6-v2 retrieval over Qdrant, answered by Llama 3.3-70B via Groq),
adapted for a multi-tenant service:

- Every chunk is tagged with user_id + document_id in its Qdrant payload.
- Retrieval is filtered to the current user, so tenants are fully isolated.
- Answers come back with structured page-level citations.

Heavy libraries are imported lazily inside functions so the web app starts
fast and only pays the cost on the first query/ingest.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from app.core.config import settings

_EMBED_DIM = 384  # all-MiniLM-L6-v2 output size

_PROMPT_TEMPLATE = """
You are a research paper assistant. Answer the question using ONLY the context provided below.
If the answer is not in the context, say "I could not find this in the provided documents."
Always mention the filename and page number where you found the answer.

Context:
{context}

Question: {question}

Answer:
"""


@lru_cache
def _embeddings():
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name=settings.embedding_model)


@lru_cache
def _client():
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, VectorParams

    client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key or None,
    )
    existing = [c.name for c in client.get_collections().collections]
    if settings.qdrant_collection not in existing:
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(size=_EMBED_DIM, distance=Distance.COSINE),
        )
    return client


@lru_cache
def _llm():
    from langchain_groq import ChatGroq

    return ChatGroq(
        model=settings.llm_model, temperature=0, api_key=settings.groq_api_key
    )


def _vectorstore():
    from langchain_qdrant import QdrantVectorStore

    return QdrantVectorStore(
        client=_client(),
        collection_name=settings.qdrant_collection,
        embedding=_embeddings(),
    )


def _user_filter(user_id: str):
    from qdrant_client.models import FieldCondition, Filter, MatchValue

    # Payload is nested under "metadata" by langchain-qdrant.
    return Filter(
        must=[FieldCondition(key="metadata.user_id", match=MatchValue(value=user_id))]
    )


def ingest_document(
    file_path: str, document_id: str, user_id: str, filename: str
) -> None:
    """Chunk a PDF and index its chunks, tagged with the owning user."""
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    pages = PyPDFLoader(file_path).load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_documents(pages)

    for chunk in chunks:
        chunk.metadata["user_id"] = user_id
        chunk.metadata["document_id"] = document_id
        chunk.metadata["filename"] = filename
        # PyPDFLoader already puts a 0-indexed "page" in metadata.

    if chunks:
        _vectorstore().add_documents(chunks)


def _load_user_chunks(user_id: str) -> list:
    """Pull a user's chunks back out of Qdrant so BM25 can index them."""
    from langchain_core.documents import Document

    points = _client().scroll(
        collection_name=settings.qdrant_collection,
        scroll_filter=_user_filter(user_id),
        limit=10000,
        with_payload=True,
        with_vectors=False,
    )[0]
    return [
        Document(
            page_content=p.payload.get("page_content", ""),
            metadata=p.payload.get("metadata", {}),
        )
        for p in points
    ]


def _bm25_search(query: str, chunks: list, k: int) -> list:
    import numpy as np
    from rank_bm25 import BM25Okapi

    if not chunks:
        return []
    tokenized = [d.page_content.lower().split() for d in chunks]
    bm25 = BM25Okapi(tokenized)
    scores = bm25.get_scores(query.lower().split())
    top = np.argsort(scores)[::-1][:k]
    return [chunks[i] for i in top if scores[i] > 0]


def _combine(vector_docs: list, bm25_docs: list, k: int) -> list:
    """Merge vector + keyword hits, de-duplicated by content."""
    seen: set[str] = set()
    combined = []
    for doc in vector_docs + bm25_docs:
        key = doc.page_content[:100]
        if key not in seen:
            seen.add(key)
            combined.append(doc)
    return combined[: k * 2]


def _format_docs(docs: list) -> str:
    return "\n\n".join(
        f"[File: {d.metadata.get('filename', 'unknown')} | "
        f"Page {d.metadata.get('page', '?')}]: {d.page_content}"
        for d in docs
    )


def _extract_sources(docs: list) -> list[dict[str, Any]]:
    seen: set[tuple] = set()
    sources = []
    for d in docs:
        m = d.metadata
        key = (m.get("document_id"), m.get("page"))
        if key not in seen:
            seen.add(key)
            sources.append(
                {
                    "document_id": str(m.get("document_id", "")),
                    "filename": m.get("filename", "unknown"),
                    "page": int(m.get("page", 0)),
                }
            )
    return sources


def answer_question(
    question: str, user_id: str, documents: list[Any]
) -> dict[str, Any]:
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.prompts import ChatPromptTemplate

    if not documents:
        return {
            "answer": (
                "You have no processed documents yet, so there is nothing to "
                "answer from. Upload a PDF first."
            ),
            "sources": [],
        }

    # Hybrid retrieval, scoped to this user only.
    vector_docs = _vectorstore().similarity_search(
        question, k=4, filter=_user_filter(user_id)
    )
    bm25_docs = _bm25_search(question, _load_user_chunks(user_id), k=4)
    retrieved = _combine(vector_docs, bm25_docs, k=4)

    prompt = ChatPromptTemplate.from_template(_PROMPT_TEMPLATE)
    chain = prompt | _llm() | StrOutputParser()
    answer = chain.invoke(
        {"context": _format_docs(retrieved), "question": question}
    )

    return {"answer": answer, "sources": _extract_sources(retrieved)}
