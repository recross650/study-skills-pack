from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from study_skills.attention_index import load_messages, run_attention
from study_skills.gbrain_ingestion import ingest_remember, retrieve
from study_skills.learner_profile import update_profile
from study_skills.yungu_classroom import collect_fixture, collect_https

ROOT = Path(__file__).resolve().parents[1]


class AttentionTests(unittest.TestCase):
    def setUp(self):
        self.messages = load_messages(ROOT / "examples/attention-messages.json")

    def test_improved_optional_signup_is_not_todo(self):
        before = run_attention(self.messages, version="before")
        improved = run_attention(self.messages)
        self.assertIn("学习技能讲座开放自愿报名", [x["summary"] for x in before["to_do"]])
        self.assertIn("学习技能讲座开放自愿报名", [x["summary"] for x in improved["take_note"]])
        self.assertNotIn("学习技能讲座开放自愿报名", [x["summary"] for x in improved["to_do"]])

    def test_repeat_run_is_idempotent_even_with_different_message_id(self):
        first = run_attention(self.messages)
        repeated_input = [dict(message, id="new-transport-id") for message in self.messages]
        second = run_attention(repeated_input, existing=first)
        self.assertEqual(first["to_do"], second["to_do"])
        self.assertEqual(first["take_note"], second["take_note"])
        self.assertEqual(first["remember"], second["remember"])
        self.assertEqual(second["stats"]["duplicates_skipped"], second["stats"]["saved_items"])

    def test_no_raw_text_is_stored(self):
        serialized = json.dumps(run_attention(self.messages), ensure_ascii=False)
        self.assertNotIn("请在12月18日23:00前提交检查点B仓库链接。", serialized)
        self.assertLessEqual(len(run_attention(self.messages)["to_do"]), 5)


class GBrainTests(unittest.TestCase):
    def test_source_survives_repeat_and_new_retrieval(self):
        with tempfile.TemporaryDirectory() as temp:
            attention = run_attention(load_messages(ROOT / "examples/attention-messages.json"))
            first = ingest_remember(attention, temp)
            second = ingest_remember(attention, temp)
            self.assertEqual(len(first["created"]), 2)
            self.assertEqual(first["total_notes"], second["total_notes"])
            self.assertEqual(len(second["created"]), 0)
            found = retrieve(temp, "单位")
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0]["source"], "物理群，老师消息")


class ProfileTests(unittest.TestCase):
    def test_evidence_then_learner_correction(self):
        evidence = json.loads((ROOT / "examples/profile-evidence.json").read_text(encoding="utf-8"))
        correction = json.loads((ROOT / "examples/profile-correction.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "profile.json"
            initial = update_profile(evidence, path)
            self.assertEqual(initial["skills"]["测试设计"]["status"], "初步掌握")
            self.assertLess(initial["skills"]["测试设计"]["confidence"], 0.7)
            corrected = update_profile([], path, correction)
            self.assertEqual(corrected["skills"]["测试设计"]["status"], "待复习")
            self.assertEqual(corrected["skills"]["测试设计"]["learner_correction"]["actor"], "learner")
            unchanged = update_profile(evidence, path)
            self.assertEqual(len(unchanged["skills"]["测试设计"]["evidence"]), 1)
            corrected_again = update_profile([], path, correction)
            self.assertEqual(len(corrected_again["corrections"]), 1)


class YunguTests(unittest.TestCase):
    def test_success_and_failure_are_structured_and_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            success = collect_fixture(ROOT / "examples/yungu-records.json", Path(temp) / "success.json")
            failure = collect_fixture(ROOT / "examples/yungu-records.json", Path(temp) / "failure.json", True)
            self.assertEqual(success["status"], "success")
            self.assertEqual(len(success["records"]), 2)
            self.assertEqual(failure["status"], "failed")
            self.assertEqual(failure["error"]["code"], "SOURCE_UNAVAILABLE")
            self.assertTrue(success["read_only"] and failure["read_only"])

    def test_http_requires_https_and_does_not_send_request_without_it(self):
        with tempfile.TemporaryDirectory() as temp:
            result = collect_https(Path(temp) / "https-failure.json")
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["error"]["code"], "CONFIGURATION_ERROR")


if __name__ == "__main__":
    unittest.main()
