# RAG Service — Multi-Tenant Document Q&A API

A production-oriented REST API that turns a Retrieval-Augmented Generation (RAG)
engine into a multi-tenant service: users sign up, upload their own research
PDFs, and ask questions that are answered strictly from those documents with
page-level citations.

This project focuses on **operationalizing** an existing RAG engine — auth,
persistence, caching, containerization, testing, and CI/CD — rather than the
retrieval logic itself.

## Tech Stack

- **API framework:** FastAPI (Python)
- **Database:** PostgreSQL (users, documents, API keys, query logs)
- **Cache / rate limiting:** Redis
- **Auth:** JWT sessions + per-user API keys
- **Vector store:** Qdrant Cloud (hosted)
- **LLM:** Llama 3.3-70B via hosted inference API
- **Containerization:** Docker + Docker Compose
- **Testing:** pytest
- **CI/CD:** GitHub Actions

## Status

In active development. See the getting-started section below to run it locally.

## Getting Started (local development)

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the development server
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/health in your browser.

## Project Structure

```
rag-service/
├── app/
│   ├── main.py          # FastAPI application entry point
│   └── core/
│       └── config.py    # Application settings (from environment)
├── tests/               # pytest test suite
├── requirements.txt     # Python dependencies
└── .env.example         # Template for environment variables
```
