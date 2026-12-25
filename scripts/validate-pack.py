"""Validate repository structure and key evidence claims before submission."""
from datetime import datetime
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
checks = []

def check(condition: bool, label: str) -> None:
    if not condition:
        raise AssertionError(label)
    checks.append(label)

skills = ["gbrain-ingestion", "learner-profile", "yungu-classroom", "attention-index"]
required_sections = ["何时使用", "输入", "步骤", "输出", "如何测试", "已知局限"]
for skill in skills:
    text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    check(all(f"## {section}" in text for section in required_sections), f"{skill}: six required sections")

checkpoint = (ROOT / "docs/checkpoint-a-semester-attention-record.md").read_text(encoding="utf-8")
check(checkpoint.count("### 第 ") == 15, "checkpoint A: exactly 15 weekly records")
check(len(re.findall(r"^### 第 \d+ 周 .* · incomplete / 不完整$", checkpoint, re.MULTILINE)) == 15, "checkpoint A: all 15 weekly headings marked incomplete")
check(all(checkpoint.count(label) >= 15 for label in ["**To do / 待办：**", "**Take note / 留意：**", "**Remember / 记住：**"]), "checkpoint A: three lists per week")

before = json.loads((EVIDENCE / "attention-before.json").read_text(encoding="utf-8"))
after = json.loads((EVIDENCE / "attention-after.json").read_text(encoding="utf-8"))
repeat = json.loads((EVIDENCE / "attention-repeat.txt").read_text(encoding="utf-8"))
check(any("讲座" in item["summary"] for item in before["to_do"]), "attention: before version contains optional-signup false alarm")
check(any("讲座" in item["summary"] for item in after["take_note"]), "attention: improved version moves optional signup to take_note")
check(not any("讲座" in item["summary"] for item in after["to_do"]), "attention: improved version removes false alarm")
for name in ("to_do", "take_note", "remember"):
    check(len(after[name]) <= 5, f"attention: {name} capped at five")
    check(all(all(key in item for key in ("date", "source", "reason")) for item in after[name]), f"attention: {name} items have date, source and reason")
check(all("text" not in item for name in ("to_do", "take_note", "remember") for item in after[name]), "attention: raw text field absent from output items")
check(repeat["stats"]["duplicates_skipped"] == 5 and repeat["stats"]["saved_items"] == 5, "attention: repeat run skips all five duplicates")

first = json.loads((EVIDENCE / "gbrain-first.txt").read_text(encoding="utf-8"))
second = json.loads((EVIDENCE / "gbrain-repeat.txt").read_text(encoding="utf-8"))
retrieval = json.loads((EVIDENCE / "new-chat-retrieval.txt").read_text(encoding="utf-8"))
check(len(first["created"]) == 2 and len(second["created"]) == 0, "gbrain: repeat ingestion creates no duplicates")
check(len(retrieval) == 1 and retrieval[0]["source"] == "物理群，老师消息", "gbrain: independent retrieval returns source")
real_recall = json.loads((EVIDENCE / "gbrain-real-new-chat.json").read_text(encoding="utf-8"))
check(real_recall["status"] == "passed" and real_recall["new_conversation_started_at"] < real_recall["completed_at"], "gbrain: real new-conversation test passed with timestamps")
check(real_recall["pasted_content"] is False and real_recall["note_content_provided"] is False, "gbrain: real recall did not require pasted notes")
check(real_recall["world_fact_id"] == 69 and set(real_recall["result_visibilities"]) == {"private", "world"}, "gbrain: real recall retains fact IDs and visibility")
check("task.yungu.org" in real_recall["source"] and real_recall["old_chat_or_repository_evidence_used_for_final_answer"] is False, "gbrain: real recall names source and excludes old-chat evidence")
check((EVIDENCE / real_recall["screenshot"]).is_file(), "gbrain: cropped real new-conversation screenshot exists")

profile_before = json.loads((EVIDENCE / "profile-before-correction.json").read_text(encoding="utf-8"))
profile_after = json.loads((EVIDENCE / "profile-after-correction.json").read_text(encoding="utf-8"))
check(profile_before["skills"]["测试设计"]["status"] == "初步掌握", "profile: evidence updates status")
check(profile_after["skills"]["测试设计"]["status"] == "待复习", "profile: learner correction overrides status")
check(profile_after["skills"]["测试设计"]["learner_correction"]["actor"] == "learner", "profile: correction actor retained")

yungu_success = json.loads((EVIDENCE / "yungu-success.json").read_text(encoding="utf-8"))
yungu_failure = json.loads((EVIDENCE / "yungu-failure.json").read_text(encoding="utf-8"))
check(yungu_success["status"] == "success" and yungu_success["read_only"], "yungu: fixture success is read-only")
check(yungu_failure["status"] == "failed" and yungu_failure["error"]["code"] == "SOURCE_UNAVAILABLE", "yungu: failure is explicit")
yungu_real = json.loads((EVIDENCE / "yungu-real-success.json").read_text(encoding="utf-8"))
check(yungu_real["status"] == "success" and yungu_real["read_only"] and yungu_real["record_count"] == len(yungu_real["records"]) == 4, "yungu: four real deidentified records collected read-only")
check(all(not any(key in record for key in ("account", "name", "cookie", "ticket", "password")) for record in yungu_real["records"]), "yungu: real records exclude account and credential fields")

scheduled = json.loads((EVIDENCE / "scheduled/summary.json").read_text(encoding="utf-8"))
check(scheduled["total"] == 3, "scheduler: three automatic runs")
check(all(run["trigger"] == "local_scheduler_automatic" and run["scheduler_status"] == "completed" for run in scheduled["runs"]), "scheduler: all runs automatically completed")
check(all(run["scheduled_for"] and run["started_at"] and run["finished_at"] for run in scheduled["runs"]), "scheduler: scheduled, start and finish times retained")

absolute_path_hits = []
for directory in ("study_skills", "skills", "docs", "examples", "evidence", "scripts", "tests"):
    for path in (ROOT / directory).rglob("*"):
        if path.is_file() and path.resolve() != Path(__file__).resolve() and path.suffix in {".py", ".md", ".json", ".txt", ".sh", ".toml", ".js"}:
            if "/Users/" in path.read_text(encoding="utf-8"):
                absolute_path_hits.append(str(path.relative_to(ROOT)))
check(not absolute_path_hits, "privacy: no local user paths in repository text")

result = {
    "validated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    "status": "passed",
    "checks_passed": len(checks),
    "checks": checks,
}
(EVIDENCE / "pack-validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"status": result["status"], "checks_passed": len(checks)}, ensure_ascii=False))
