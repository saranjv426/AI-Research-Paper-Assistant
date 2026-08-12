def route_after_retrieve_mode(mode: str) -> str:
    return {
        "ask": "answer",
        "summarize": "summarize",
        "compare": "compare",
        "gaps": "gaps",
    }.get(mode, "answer")
