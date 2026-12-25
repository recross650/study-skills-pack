"""Evidence-based learner profile with uncertainty and learner corrections."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

VALID_CORRECTIONS = {"未评估", "待复习", "初步掌握", "已掌握"}


def _read(path: Path, default: Any) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def _write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def update_profile(
    evidence_items: list[dict[str, Any]],
    profile_path: str | Path,
    correction: dict[str, Any] | None = None,
) -> dict[str, Any]:
    path = Path(profile_path)
    profile = _read(path, {"schema_version": 1, "skills": {}, "corrections": []})
    profile.setdefault("skills", {})
    profile.setdefault("corrections", [])

    for evidence in evidence_items:
        for field in ("id", "date", "skill", "demonstrated", "evidence"):
            if field not in evidence:
                raise ValueError(f"evidence is missing {field}")
        skill = profile["skills"].setdefault(
            evidence["skill"],
            {"status": "未评估", "confidence": 0.0, "uncertainty": "尚无证据", "evidence": []},
        )
        if any(old["id"] == evidence["id"] for old in skill["evidence"]):
            continue
        skill["evidence"].append(evidence)
        skill["evidence"].sort(key=lambda item: (item["date"], item["id"]))
        count = len(skill["evidence"])
        demonstrated = sum(bool(item["demonstrated"]) for item in skill["evidence"])
        ratio = demonstrated / count
        skill["confidence"] = round(min(0.9, 0.25 + 0.3 * count) * ratio, 2)
        skill["status"] = "初步掌握" if ratio >= 0.5 else "待复习"
        skill["updated"] = max(item["date"] for item in skill["evidence"])
        skill["uncertainty"] = (
            f"仅基于 {count} 条去标识化证据，需由学习者复核"
            if count < 3
            else f"基于 {count} 条证据，仍允许学习者纠正"
        )

    if correction:
        for field in ("date", "skill", "status", "reason"):
            if field not in correction:
                raise ValueError(f"correction is missing {field}")
        if correction["status"] not in VALID_CORRECTIONS:
            raise ValueError("invalid correction status")
        correction_record = {**correction, "actor": "learner"}
        if correction_record not in profile["corrections"]:
            profile["corrections"].append(correction_record)
        skill = profile["skills"].setdefault(
            correction["skill"],
            {"status": "未评估", "confidence": 0.0, "uncertainty": "尚无证据", "evidence": []},
        )
        skill["status"] = correction["status"]
        skill["confidence"] = 1.0 if correction["status"] == "已掌握" else skill["confidence"]
        skill["updated"] = correction["date"]
        skill["uncertainty"] = "学习者已人工纠正；后续新证据可再次触发复核"
        skill["learner_correction"] = correction_record

    profile["review_queue"] = sorted(
        skill_name
        for skill_name, skill in profile["skills"].items()
        if skill["status"] == "待复习" or (skill["confidence"] < 0.7 and skill["status"] != "已掌握")
    )
    _write(path, profile)
    return profile
