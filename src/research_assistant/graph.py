from pathlib import Path
from typing import Literal, TypedDict

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from langgraph.graph import END, StateGraph

from research_assistant.config import Settings, get_settings
from research_assistant.llm import build_chat_model
from research_assistant.prompts import COMPARE_PROMPT, GAP_PROMPT, QA_PROMPT, SUMMARY_PROMPT
from research_assistant.routing import route_after_retrieve_mode
from research_assistant.text_utils import compact_sources
from research_assistant.vectorstore import index_pdf, retrieve


WorkflowMode = Literal["ingest", "ask", "compare", "gaps", "summarize"]


class ResearchState(TypedDict, total=False):
    mode: WorkflowMode
    file_paths: list[str]
    question: str
    top_k: int
    retrieved_docs: list[Document]
    indexed_chunks: int
    answer: str
    sources: list[dict[str, object]]


def _format_docs(docs: list[Document]) -> str:
    blocks = []
    for idx, doc in enumerate(docs, start=1):
        title = doc.metadata.get("title") or doc.metadata.get("source") or "Unknown paper"
        page = doc.metadata.get("page")
        page_label = f", page {int(page) + 1}" if isinstance(page, int) else ""
        blocks.append(f"[{idx}] {title}{page_label}\n{doc.page_content}")
    return "\n\n".join(blocks)


def _invoke_llm(prompt: str, settings: Settings) -> str:
    model = build_chat_model(settings)
    response = model.invoke([HumanMessage(content=prompt)])
    return str(response.content)


def ingest_node(state: ResearchState, settings: Settings) -> ResearchState:
    total = 0
    for file_path in state.get("file_paths", []):
        total += index_pdf(Path(file_path), settings)
    return {"indexed_chunks": total, "answer": f"Indexed {total} chunks."}


def retrieve_node(state: ResearchState, settings: Settings) -> ResearchState:
    mode = state["mode"]
    question = state.get("question") or {
        "summarize": "Summarize the main contributions and limitations of these papers.",
        "compare": "Compare methods, datasets, findings, and limitations across these papers.",
        "gaps": "Find important research gaps and future work opportunities.",
    }.get(mode, "")
    docs = retrieve(question, settings, top_k=state.get("top_k", 6))
    return {"retrieved_docs": docs, "sources": compact_sources(doc.metadata for doc in docs)}


def summarize_node(state: ResearchState, settings: Settings) -> ResearchState:
    context = _format_docs(state.get("retrieved_docs", []))
    return {"answer": _invoke_llm(SUMMARY_PROMPT.format(context=context), settings)}


def answer_node(state: ResearchState, settings: Settings) -> ResearchState:
    context = _format_docs(state.get("retrieved_docs", []))
    prompt = QA_PROMPT.format(question=state.get("question", ""), context=context)
    return {"answer": _invoke_llm(prompt, settings)}


def compare_node(state: ResearchState, settings: Settings) -> ResearchState:
    context = _format_docs(state.get("retrieved_docs", []))
    return {"answer": _invoke_llm(COMPARE_PROMPT.format(context=context), settings)}


def gaps_node(state: ResearchState, settings: Settings) -> ResearchState:
    context = _format_docs(state.get("retrieved_docs", []))
    return {"answer": _invoke_llm(GAP_PROMPT.format(context=context), settings)}


def route_after_retrieve(state: ResearchState) -> str:
    return route_after_retrieve_mode(state["mode"])


def build_graph(settings: Settings | None = None):
    resolved_settings = settings or get_settings()
    graph = StateGraph(ResearchState)

    graph.add_node("ingest", lambda state: ingest_node(state, resolved_settings))
    graph.add_node("retrieve", lambda state: retrieve_node(state, resolved_settings))
    graph.add_node("summarize", lambda state: summarize_node(state, resolved_settings))
    graph.add_node("answer", lambda state: answer_node(state, resolved_settings))
    graph.add_node("compare", lambda state: compare_node(state, resolved_settings))
    graph.add_node("gaps", lambda state: gaps_node(state, resolved_settings))

    graph.set_conditional_entry_point(
        lambda state: "ingest" if state["mode"] == "ingest" else "retrieve",
        {"ingest": "ingest", "retrieve": "retrieve"},
    )
    graph.add_edge("ingest", END)
    graph.add_conditional_edges(
        "retrieve",
        route_after_retrieve,
        {"answer": "answer", "summarize": "summarize", "compare": "compare", "gaps": "gaps"},
    )
    graph.add_edge("answer", END)
    graph.add_edge("summarize", END)
    graph.add_edge("compare", END)
    graph.add_edge("gaps", END)

    return graph.compile()


def run_workflow(state: ResearchState, settings: Settings | None = None) -> ResearchState:
    return build_graph(settings).invoke(state)
