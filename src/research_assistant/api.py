import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from research_assistant.config import get_settings
from research_assistant.graph import run_workflow
from research_assistant.llm import MissingLLMConfigurationError

settings = get_settings()

app = FastAPI(
    title="AI Research Paper Assistant",
    version="0.1.0",
    description="Research assistant powered by LangGraph, LangChain, RAG, and LLMs.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)


class CorpusRequest(BaseModel):
    top_k: int = Field(default=8, ge=1, le=30)


class AssistantResponse(BaseModel):
    answer: str
    sources: list[dict[str, object]] = []


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _safe_upload_path(file: UploadFile) -> Path:
    original = Path(file.filename or "paper.pdf").name
    if not original.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail=f"{original} is not a PDF.")
    return settings.upload_dir / f"{uuid4().hex}_{original}"


@app.post("/papers/upload")
def upload_papers(files: list[UploadFile] = File(...)) -> dict[str, object]:
    saved_paths: list[str] = []
    try:
        for file in files:
            target = _safe_upload_path(file)
            size = 0
            with target.open("wb") as buffer:
                while chunk := file.file.read(1024 * 1024):
                    size += len(chunk)
                    if size > settings.max_upload_bytes:
                        raise HTTPException(status_code=413, detail=f"{file.filename} is too large.")
                    buffer.write(chunk)
            saved_paths.append(str(target))

        result = run_workflow({"mode": "ingest", "file_paths": saved_paths}, settings)
        return {
            "message": "Papers uploaded and indexed.",
            "files": [Path(path).name for path in saved_paths],
            "indexed_chunks": result.get("indexed_chunks", 0),
        }
    except MissingLLMConfigurationError as exc:
        for path in saved_paths:
            Path(path).unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception:
        for path in saved_paths:
            Path(path).unlink(missing_ok=True)
        raise
    finally:
        for file in files:
            file.file.close()


@app.post("/papers/ask", response_model=AssistantResponse)
def ask_papers(payload: AskRequest) -> AssistantResponse:
    result = run_workflow(
        {"mode": "ask", "question": payload.question, "top_k": payload.top_k},
        settings,
    )
    return AssistantResponse(answer=result.get("answer", ""), sources=result.get("sources", []))


@app.post("/papers/summary", response_model=AssistantResponse)
def summarize_papers(payload: CorpusRequest) -> AssistantResponse:
    result = run_workflow({"mode": "summarize", "top_k": payload.top_k}, settings)
    return AssistantResponse(answer=result.get("answer", ""), sources=result.get("sources", []))


@app.post("/papers/compare", response_model=AssistantResponse)
def compare_papers(payload: CorpusRequest) -> AssistantResponse:
    result = run_workflow({"mode": "compare", "top_k": payload.top_k}, settings)
    return AssistantResponse(answer=result.get("answer", ""), sources=result.get("sources", []))


@app.post("/papers/gaps", response_model=AssistantResponse)
def research_gaps(payload: CorpusRequest) -> AssistantResponse:
    result = run_workflow({"mode": "gaps", "top_k": payload.top_k}, settings)
    return AssistantResponse(answer=result.get("answer", ""), sources=result.get("sources", []))


@app.delete("/papers")
def clear_local_data() -> dict[str, str]:
    """Local development reset endpoint. Put this behind auth before production exposure."""
    shutil.rmtree(settings.upload_dir, ignore_errors=True)
    shutil.rmtree(settings.vector_db_dir, ignore_errors=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_db_dir.mkdir(parents=True, exist_ok=True)
    return {"message": "Local uploads and vector database cleared."}
