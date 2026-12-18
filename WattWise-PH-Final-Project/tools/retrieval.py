"""Knowledge base retrieval for WattWise PH (SDG 7: Affordable and Clean Energy)."""

import json
import re
from functools import lru_cache
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "my", "of", "on", "or",
    "the", "to", "what", "when", "where", "which", "who", "why", "with", "you",
}


def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return {t for t in tokens if len(t) > 1 and t not in STOPWORDS}


@lru_cache(maxsize=1)
def _load_passages() -> list[dict]:
    passages: list[dict] = []
    if not KNOWLEDGE_DIR.exists():
        return passages

    for path in sorted(KNOWLEDGE_DIR.iterdir()):
        if path.name.startswith(".") or not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in {".md", ".txt"}:
            raw = path.read_text(encoding="utf-8")
            sections = re.split(r"(?=^##\s+)", raw, flags=re.MULTILINE)
            for section in sections:
                text = section.strip()
                if not text:
                    continue
                first_line = text.splitlines()[0].lstrip("#").strip()
                passages.append({
                    "source": path.name,
                    "section": first_line[:80],
                    "content": text[:900],
                    "tokens": _tokenize(text),
                })
        elif suffix == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for item in data:
                    if not isinstance(item, dict):
                        continue
                    text = "; ".join(f"{k}: {v}" for k, v in item.items())
                    passages.append({
                        "source": path.name,
                        "section": str(item.get("appliance", "Reference Item"))[:80],
                        "content": text[:500],
                        "tokens": _tokenize(text),
                    })
    return passages


def search(query: str, top_k: int = 3) -> dict:
    """Retrieve the most relevant passages from knowledge/ for a user query."""
    query_tokens = _tokenize(query)
    if not query_tokens:
        return {
            "status": "no_match",
            "matches": [],
            "note": "Query had no searchable keywords.",
        }

    scored: list[tuple[int, dict]] = []
    for passage in _load_passages():
        overlap = len(query_tokens & passage["tokens"])
        if overlap > 0:
            scored.append((overlap, passage))

    scored.sort(key=lambda item: item[0], reverse=True)
    top_k = max(1, min(top_k, 5))
    matches = [
        {
            "source": p["source"],
            "section": p["section"],
            "content": p["content"],
        }
        for _, p in scored[:top_k]
    ]

    if not matches:
        return {
            "status": "no_match",
            "matches": [],
            "note": "No relevant passage found in the SDG 7 knowledge base.",
        }
    return {"status": "ok", "matches": matches}
