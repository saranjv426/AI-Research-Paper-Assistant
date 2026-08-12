# AI Research Paper Assistant

## Technology Used

| Layer | Technology |
| --- | --- |
| Agent orchestration | LangGraph |
| LLM application framework | LangChain |
| Language model | OpenAI-compatible chat models via `langchain-openai` |
| Retrieval augmented generation | LangChain retrievers + Chroma vector database |
| Embeddings | OpenAI-compatible embeddings |
| Backend API | FastAPI + Uvicorn |
| Frontend | Streamlit |
| PDF ingestion | PyPDF / LangChain document loaders |
| Validation/config | Pydantic Settings |
| Testing/linting | Pytest + Ruff |
| Deployment | Docker + Docker Compose |

## What It Solves

Students and researchers spend hours reading dense papers, extracting contributions, comparing methods, and finding research gaps. This app turns a folder of research PDFs into an interactive assistant that can summarize papers, answer grounded questions, compare uploaded work, and suggest potential research gaps with citations back to source documents.

## Features

- Upload and index research papers as PDFs.
- Generate beginner-friendly summaries.
- Ask questions across the uploaded paper collection.
- Compare papers by methods, datasets, findings, and limitations.
- Suggest research gaps grounded in retrieved evidence.
- LangGraph workflow with distinct nodes for ingestion, retrieval, synthesis, comparison, and gap analysis.
- Persistent local vector database using Chroma.
- REST API for integration and Streamlit UI for demos.
- Dockerized runtime with environment-based configuration.

## Architecture

```text
PDF Upload
  -> FastAPI
  -> LangGraph workflow
  -> LangChain PDF loader + splitter
  -> Chroma vector store
  -> Retriever
  -> LLM synthesis
  -> API / Streamlit response
```

LangGraph is used because this is a multi-step research workflow, not a single prompt. Each node is responsible for one production concern: ingesting files, retrieving evidence, summarizing, comparing, or proposing research gaps.

## Quick Start

1. Create an environment file:

```bash
cp .env.example .env
```

2. Add your model credentials:

```bash
OPENAI_API_KEY=your_key_here
```

3. Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

4. Start the API:

```bash
uvicorn research_assistant.api:app --reload --host 0.0.0.0 --port 8000
```

5. Start the UI in another terminal:

```bash
streamlit run app/streamlit_app.py
```

## Docker

```bash
docker compose up --build
```

The API runs at `http://localhost:8000`. The Streamlit UI runs at `http://localhost:8501`.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Service health check |
| `POST` | `/papers/upload` | Upload and index one or more PDFs |
| `POST` | `/papers/ask` | Ask a question across indexed papers |
| `POST` | `/papers/compare` | Compare selected papers or the whole corpus |
| `POST` | `/papers/gaps` | Generate research-gap suggestions |

## Example API Usage

```bash
curl -F "files=@paper.pdf" http://localhost:8000/papers/upload
```

```bash
curl -X POST http://localhost:8000/papers/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What are the main limitations of these papers?","top_k":5}'
```

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `OPENAI_API_KEY` | required for real LLM calls | API key for OpenAI-compatible model calls |
| `CHAT_MODEL` | `gpt-4o-mini` | Chat model used for summaries and answers |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model for Chroma |
| `VECTOR_DB_DIR` | `data/chroma` | Persistent vector database path |
| `UPLOAD_DIR` | `data/uploads` | Uploaded PDF storage path |
| `CHUNK_SIZE` | `1200` | Text chunk size |
| `CHUNK_OVERLAP` | `180` | Text chunk overlap |
| `MAX_UPLOAD_MB` | `25` | Upload limit per PDF |
| `API_BASE_URL` | `http://localhost:8000` | Used by Streamlit UI |

## Production Notes

- Keep uploaded files in object storage such as S3 for multi-instance deployments.
- Move Chroma to a managed vector store when scaling beyond local persistence.
- Add authentication before exposing the API publicly.
- Enable LangSmith tracing for observability and prompt evaluation.
- Use a background queue for large PDF batches.
- Add a human review step for published summaries or high-stakes research decisions.

## Quality Checks

```bash
ruff check .
pytest
```

