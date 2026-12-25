"""Create three short, genuine scheduled runs using synthetic data only."""
from datetime import datetime, timedelta
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
now = datetime.now().astimezone()
scheduled_dir = ROOT / "evidence" / "scheduled"
scheduled_dir.mkdir(parents=True, exist_ok=True)
jobs = [
    {
        "id": "scheduled-yungu",
        "action": "yungu_collect",
        "scheduled_for": (now + timedelta(seconds=45)).isoformat(timespec="seconds"),
        "args": {
            "fixture": str(ROOT / "examples/yungu-records.json"),
            "output": str(scheduled_dir / "yungu-output.json"),
        },
    },
    {
        "id": "scheduled-attention",
        "action": "attention_digest",
        "scheduled_for": (now + timedelta(seconds=75)).isoformat(timespec="seconds"),
        "args": {
            "input": str(ROOT / "examples/attention-messages.json"),
            "output": str(scheduled_dir / "attention-output.json"),
        },
    },
    {
        "id": "scheduled-gbrain",
        "action": "gbrain_update",
        "scheduled_for": (now + timedelta(seconds=105)).isoformat(timespec="seconds"),
        "args": {
            "attention": str(scheduled_dir / "attention-output.json"),
            "store": str(scheduled_dir / "gbrain-store"),
            "output": str(scheduled_dir / "gbrain-output.json"),
        },
    },
]
config = {
    "created_at": now.isoformat(timespec="seconds"),
    "mode": "one_time_verification_with_absolute_timestamps",
    "data_class": "synthetic_only",
    "evidence_dir": str(scheduled_dir),
    "jobs": jobs,
}
path = ROOT / "evidence" / "runtime-schedule.json"
path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(path)
