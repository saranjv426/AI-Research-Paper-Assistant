import re
from collections.abc import Iterable


SECTION_PATTERNS = {
    "abstract": re.compile(r"\babstract\b", re.IGNORECASE),
    "introduction": re.compile(r"\b(1\.?\s*)?introduction\b", re.IGNORECASE),
    "methods": re.compile(r"\b(methodology|methods?|approach)\b", re.IGNORECASE),
    "results": re.compile(r"\b(results?|experiments?|evaluation)\b", re.IGNORECASE),
    "limitations": re.compile(r"\b(limitations?|threats to validity)\b", re.IGNORECASE),
    "conclusion": re.compile(r"\b(conclusion|future work)\b", re.IGNORECASE),
}


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def detect_sections(text: str) -> dict[str, str]:
    """Best-effort section extraction for noisy PDF text."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    current = "unknown"
    sections: dict[str, list[str]] = {"unknown": []}

    for line in lines:
        matched = next((name for name, pattern in SECTION_PATTERNS.items() if pattern.fullmatch(line)), None)
        if matched:
            current = matched
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)

    return {name: normalize_whitespace(" ".join(parts)) for name, parts in sections.items() if parts}


def compact_sources(sources: Iterable[dict[str, object]]) -> list[dict[str, object]]:
    seen: set[tuple[str, int | None]] = set()
    compacted: list[dict[str, object]] = []

    for source in sources:
        title = str(source.get("title") or source.get("source") or "Unknown paper")
        page = source.get("page")
        page_num = int(page) if isinstance(page, int) else None
        key = (title, page_num)
        if key in seen:
            continue
        seen.add(key)
        compacted.append({"title": title, "page": page_num})

    return compacted
