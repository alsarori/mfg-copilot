# Manufacturing Knowledge Copilot

A retrieval-augmented assistant that answers questions over equipment manuals,
SOPs and maintenance logs, with citations. Built with FastAPI, Postgres + pgvector.

> Status: in development. All documents are public or synthetic; no employer data.

## Run locally

    uv sync
    uv run pytest

## Roadmap
- [ ] Document ingestion and chunking
- [ ] Hybrid search + reranking
- [ ] Answer generation with citations
- [ ] Evaluation suite