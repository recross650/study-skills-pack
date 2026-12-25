"""DingTalk Attention Index with deterministic, privacy-safe outputs.

Input messages must already contain a short, de-identified summary. Raw message
text is used only for classification and is never written to the result.
"""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any

LISTS = ("to_do", "take_note", "remember")
TODO_RE = re.compile(r"(?:请|需要|必须|务必).{0,16}(?:提交|完成|报名|回复|准备)|截止|(?:^|\s)DDL(?:\s|$)", re.I)
OPTIONAL_RE = re.compile(r"自愿|可选|任选|不作提交|无需提交|不要求|有兴趣者")
REMEMBER_RE = re.compile(r"以后|每份|所有答案|评分标准|长期|复习时|追踪关系|都要写|统一要求")
NOTE_RE = re.compile(r"讲座|开放报名|参考|推荐|拓展|练习|资源|选做")
DEADLINE_RE = re.compile(r"(\d{1,2}月\d{1,2}日(?:\s*\d{1,2}:\d{2})?)前")


def _fingerprint(message: dict[str, Any]) -> str:
    normalized = "|".join(
        str(message.get(field, "")).strip().casefold()
        for field in ("date", "source", "summary")
    )
    return sha256(normalized.encode("utf-8")).hexdigest()[:16]


def _deadline(text: str) -> str | None:
    match = DEADLINE_RE.search(text)
    return match.group(1) if match else None


def classify(message: dict[str, Any], version: str = "improved") -> tuple[str, str, str | None]:
    """Return list name, one-line reason and optional deadline."""
    text = message["text"]
    optional = bool(OPTIONAL_RE.search(text)) if version == "improved" else False
    explicit_must = bool(re.search(r"必须|务必|需要", text))
    old_signup_match = version == "before" and bool(re.search(r"报名", text))
    if (TODO_RE.search(text) or old_signup_match) and (not optional or explicit_must):
        deadline = _deadline(text)
        reason = "包含明确行动要求" + ("，需按期处理" if deadline else "")
        return "to_do", reason, deadline
    if REMEMBER_RE.search(text):
        return "remember", "包含跨周仍有效的学习规则或方法", None
    if optional or NOTE_RE.search(text):
        return "take_note", "可选或有参考价值，但不要求行动", None
    return "ignored", "没有明确行动要求或跨周价值", None


def run_attention(
    messages: list[dict[str, Any]],
    existing: dict[str, list[dict[str, Any]]] | None = None,
    version: str = "improved",
    max_items: int = 5,
) -> dict[str, Any]:
    """Classify messages and merge idempotently with an existing weekly result."""
    if version not in {"before", "improved"}:
        raise ValueError("version must be 'before' or 'improved'")
    merged: dict[str, dict[str, dict[str, Any]]] = {name: {} for name in LISTS}
    for name in LISTS:
        for item in (existing or {}).get(name, []):
            key = item.get("id") or _fingerprint(item)
            merged[name][key] = item

    duplicates = 0
    ignored = 0
    for message in messages:
        for field in ("date", "source", "summary", "text"):
            if not str(message.get(field, "")).strip():
                raise ValueError(f"message is missing {field}")
        date.fromisoformat(message["date"])
        category, reason, deadline = classify(message, version)
        if category == "ignored":
            ignored += 1
            continue
        item = {
            "id": _fingerprint(message),
            "date": message["date"],
            "source": message["source"],
            "summary": message["summary"],
            "reason": reason,
        }
        if deadline:
            item["deadline"] = deadline
        if item["id"] in merged[category]:
            duplicates += 1
            continue
        merged[category][item["id"]] = item

    result: dict[str, Any] = {
        "schema_version": 1,
        "index_version": version,
        "privacy": "de-identified summaries only; raw chat text is not stored",
    }
    for name in LISTS:
        ordered = sorted(merged[name].values(), key=lambda item: (item["date"], item["id"]))
        result[name] = ordered[:max_items]
    result["stats"] = {
        "input_messages": len(messages),
        "duplicates_skipped": duplicates,
        "ignored": ignored,
        "saved_items": sum(len(result[name]) for name in LISTS),
    }
    return result


def load_messages(path: str | Path) -> list[dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("attention input must be a JSON array")
    return data


def save_week(result: dict[str, Any], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
