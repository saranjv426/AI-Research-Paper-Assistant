from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from research_assistant.config import Settings
from research_assistant.llm import build_embeddings
from research_assistant.text_utils import normalize_whitespace


COLLECTION_NAME = "research_papers"


def load_pdf(path: Path) -> list[Document]:
    loader = PyPDFLoader(str(path))
    docs = loader.load()
    for doc in docs:
        doc.metadata["title"] = path.stem
        doc.metadata["source"] = path.name
    return docs


def split_documents(docs: list[Document], settings: Settings) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    for chunk in chunks:
        chunk.page_content = normalize_whitespace(chunk.page_content)
        chunk.metadata.setdefault("chunk_id", str(uuid4()))
    return chunks


def get_vectorstore(settings: Settings) -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=build_embeddings(settings),
        persist_directory=str(settings.vector_db_dir),
    )


def index_pdf(path: Path, settings: Settings) -> int:
    docs = load_pdf(path)
    chunks = split_documents(docs, settings)
    vectorstore = get_vectorstore(settings)
    vectorstore.add_documents(chunks)
    return len(chunks)


def retrieve(query: str, settings: Settings, top_k: int = 5) -> list[Document]:
    vectorstore = get_vectorstore(settings)
    return vectorstore.as_retriever(search_kwargs={"k": top_k}).invoke(query)
