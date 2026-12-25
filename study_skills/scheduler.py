"""Small local scheduler used to produce genuine automatic-run evidence.

The runtime file contains absolute ISO timestamps. The scheduler, not a human,
triggers each action when its scheduled time arrives.
"""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import time
import traceback
from typing import Any

from .attention_index import load_messages, run_attention, save_week
from .gbrain_ingestion import ingest_remember
from .learner_profile import update_profile
from .yungu_classroom import collect_fixture


def _now() -> datetime:
    return datetime.now().astimezone()


def _write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _execute(action: str, args: dict[str, Any]) -> dict[str, Any]:
    if action == "yungu_collect":
        return collect_fixture(args["fixture"], args["output"], args.get("simulate_failure", False))
    if action == "attention_digest":
        result = run_attention(load_messages(args["input"]))
        save_week(result, args["output"])
        return result
    if action == "gbrain_update":
        attention = json.loads(Path(args["attention"]).read_text(encoding="utf-8"))
        result = ingest_remember(attention, args["store"])
        _write(Path(args["output"]), result)
        return result
    if action == "profile_update":
        evidence = json.loads(Path(args["evidence"]).read_text(encoding="utf-8"))
        correction = json.loads(Path(args["correction"]).read_text(encoding="utf-8")) if args.get("correction") else None
        return update_profile(evidence, args["profile"], correction)
    raise ValueError(f"unknown scheduled action: {action}")


def run_schedule(config_path: str | Path) -> list[dict[str, Any]]:
    config_file = Path(config_path)
    config = json.loads(config_file.read_text(encoding="utf-8"))
    evidence_dir = Path(config["evidence_dir"])
    evidence_dir.mkdir(parents=True, exist_ok=True)
    logs = []
    for entry in sorted(config["jobs"], key=lambda job: job["scheduled_for"]):
        scheduled = datetime.fromisoformat(entry["scheduled_for"])
        delay = max(0.0, (scheduled - _now()).total_seconds())
        if delay:
            time.sleep(delay)
        started = _now()
        log: dict[str, Any] = {
            "job_id": entry["id"],
            "action": entry["action"],
            "trigger": "local_scheduler_automatic",
            "scheduled_for": scheduled.isoformat(timespec="seconds"),
            "started_at": started.isoformat(timespec="seconds"),
            "data_class": "synthetic_only",
        }
        try:
            result = _execute(entry["action"], entry.get("args", {}))
            log["finished_at"] = _now().isoformat(timespec="seconds")
            log["scheduler_status"] = "completed"
            log["action_status"] = result.get("status", "success")
            if entry["action"] == "attention_digest":
                log["saved_items"] = result["stats"]["saved_items"]
            if entry["action"] == "gbrain_update":
                log["created_notes"] = len(result["created"])
                log["duplicates_skipped"] = len(result["duplicates_skipped"])
            if entry["action"] == "profile_update":
                log["review_queue"] = result["review_queue"]
            log["output"] = entry.get("args", {}).get("output", entry.get("args", {}).get("profile"))
        except Exception as exc:
            log["finished_at"] = _now().isoformat(timespec="seconds")
            log["scheduler_status"] = "failed"
            log["error"] = type(exc).__name__
            log["traceback"] = traceback.format_exc(limit=1)
        _write(evidence_dir / f"{entry['id']}.json", log)
        logs.append(log)
    _write(evidence_dir / "summary.json", {"runs": logs, "total": len(logs)})
    return logs


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run timestamped study-skill jobs")
    parser.add_argument("config", help="runtime schedule JSON")
    args = parser.parse_args()
    print(json.dumps(run_schedule(args.config), ensure_ascii=False, indent=2))
