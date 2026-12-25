"""Read-only Yungu Classroom collection with structured failure reporting."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any
from urllib import request
from urllib.parse import urlparse


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _write(path: str | Path, data: dict[str, Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _success(records: list[dict[str, Any]], mode: str) -> dict[str, Any]:
    return {
        "status": "success",
        "mode": mode,
        "read_only": True,
        "collected_at": _now(),
        "source": "Yungu Classroom (synthetic fixture)" if mode == "fixture" else "Yungu Classroom (own account)",
        "records": records,
    }


def collect_fixture(fixture_path: str | Path, output_path: str | Path, simulate_failure: bool = False) -> dict[str, Any]:
    """Collect synthetic data, or demonstrate a clear non-destructive failure."""
    if simulate_failure:
        result = {
            "status": "failed",
            "mode": "fixture",
            "read_only": True,
            "collected_at": _now(),
            "error": {
                "code": "SOURCE_UNAVAILABLE",
                "message": "无法读取课程来源；未提交或修改任何数据，请检查来源后重试。",
            },
            "records": [],
        }
    else:
        try:
            records = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
            if not isinstance(records, list):
                raise ValueError("fixture must contain a JSON array")
            result = _success(records, "fixture")
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            result = {
                "status": "failed",
                "mode": "fixture",
                "read_only": True,
                "collected_at": _now(),
                "error": {"code": type(exc).__name__, "message": "采集失败；未提交或修改任何数据。"},
                "records": [],
            }
    _write(output_path, result)
    return result


def collect_https(output_path: str | Path) -> dict[str, Any]:
    """GET the user's own read-only endpoint; credentials remain in environment."""
    base_url = os.environ.get("YUNGU_BASE_URL", "")
    token = os.environ.get("YUNGU_TOKEN", "")
    parsed = urlparse(base_url)
    if parsed.scheme != "https" or not parsed.netloc:
        result = {
            "status": "failed",
            "mode": "https",
            "read_only": True,
            "collected_at": _now(),
            "error": {"code": "CONFIGURATION_ERROR", "message": "YUNGU_BASE_URL 必须是有效的 HTTPS 只读接口。"},
            "records": [],
        }
        _write(output_path, result)
        return result
    headers = {"Accept": "application/json", "User-Agent": "study-skills-pack/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        req = request.Request(base_url, headers=headers, method="GET")
        with request.urlopen(req, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
        records = payload.get("records", payload) if isinstance(payload, dict) else payload
        if not isinstance(records, list):
            raise ValueError("response does not contain a record array")
        result = _success(records, "https")
    except Exception as exc:
        # Never include URL, headers, response bodies or credentials in failures.
        result = {
            "status": "failed",
            "mode": "https",
            "read_only": True,
            "collected_at": _now(),
            "error": {"code": type(exc).__name__, "message": "只读采集失败；未提交或修改任何数据，请检查网络、权限和接口配置。"},
            "records": [],
        }
    _write(output_path, result)
    return result
