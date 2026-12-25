"""A local reference adapter for durable, source-preserving GBrain notes."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any


def _slug(text: str) -> str:
    ascii_words = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return ascii_words[:36] or "remember-note"


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ingest_remember(attention_result: dict[str, Any], store_dir: str | Path) -> dict[str, Any]:
    """Save Remember items once, retaining their dates, sources and reasons."""
    store = Path(store_dir)
    notes = store / "notes"
    notes.mkdir(parents=True, exist_ok=True)
    index_path = store / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    created: list[str] = []
    duplicates: list[str] = []

    for item in attention_result.get("remember", []):
        basis = "|".join(item.get(field, "") for field in ("date", "source", "summary"))
        fingerprint = item.get("id") or sha256(basis.encode("utf-8")).hexdigest()[:16]
        if fingerprint in index:
            duplicates.append(fingerprint)
            continue
        filename = f"{item['date']}-{_slug(item['summary'])}-{fingerprint[:8]}.md"
        relative_path = f"notes/{filename}"
        content = (
            "---\n"
            "type: remember\n"
            f"date: {item['date']}\n"
            f"source: {json.dumps(item['source'], ensure_ascii=False)}\n"
            f"fingerprint: {fingerprint}\n"
            "privacy: synthetic-or-deidentified\n"
            "---\n\n"
            f"# {item['summary']}\n\n"
            f"- 日期：{item['date']}\n"
            f"- 来源：{item['source']}\n"
            f"- 保存理由：{item['reason']}\n"
        )
        (store / relative_path).write_text(content, encoding="utf-8")
        index[fingerprint] = {
            "path": relative_path,
            "date": item["date"],
            "source": item["source"],
            "summary": item["summary"],
        }
        created.append(relative_path)

    _write_json(index_path, index)
    return {"created": created, "duplicates_skipped": duplicates, "total_notes": len(index)}


def retrieve(store_dir: str | Path, query: str) -> list[dict[str, Any]]:
    """Retrieve source-attributed notes without needing the original chat."""
    store = Path(store_dir)
    index_path = store / "index.json"
    if not index_path.exists():
        return []
    index = json.loads(index_path.read_text(encoding="utf-8"))
    terms = [term.casefold() for term in query.split() if term.strip()]
    matches = []
    for fingerprint, metadata in index.items():
        haystack = f"{metadata['summary']} {metadata['source']}".casefold()
        if all(term in haystack for term in terms):
            matches.append({"fingerprint": fingerprint, **metadata})
    return sorted(matches, key=lambda item: (item["date"], item["fingerprint"]))
