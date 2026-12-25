"""Remove local absolute paths from evidence without changing run results."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
changed = []
for path in EVIDENCE.rglob("*"):
    if path.is_file() and path.suffix in {".json", ".txt", ".md"}:
        text = path.read_text(encoding="utf-8")
        sanitized = text.replace(str(ROOT), "<repo>")
        if sanitized != text:
            path.write_text(sanitized, encoding="utf-8")
            changed.append(str(path.relative_to(ROOT)))
print(f"Sanitized {len(changed)} evidence files; timestamps and results unchanged.")
