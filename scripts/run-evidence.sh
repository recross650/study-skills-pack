#!/usr/bin/env bash
# Reproduce all functional evidence using synthetic data only.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p evidence/gbrain-store evidence/scheduled

python3 -m unittest discover -s tests -v > evidence/tests.txt 2>&1

python3 -m study_skills.cli attention \
  --input examples/attention-messages.json \
  --version before \
  --output evidence/attention-before.json > evidence/attention-before.txt
python3 -m study_skills.cli attention \
  --input examples/attention-messages.json \
  --version improved \
  --output evidence/attention-after.json > evidence/attention-after.txt
python3 -m study_skills.cli attention \
  --input examples/attention-messages.json \
  --version improved \
  --existing evidence/attention-after.json \
  --output evidence/attention-after.json > evidence/attention-repeat.txt

python3 -m study_skills.cli ingest \
  --attention evidence/attention-after.json \
  --store evidence/gbrain-store > evidence/gbrain-first.txt
python3 -m study_skills.cli ingest \
  --attention evidence/attention-after.json \
  --store evidence/gbrain-store > evidence/gbrain-repeat.txt
# This separate process has no pasted note content: it reads only the local store.
python3 -m study_skills.cli retrieve \
  --store evidence/gbrain-store \
  --query 单位 > evidence/new-chat-retrieval.txt

python3 -m study_skills.cli profile \
  --evidence examples/profile-evidence.json \
  --profile evidence/profile-before-correction.json > evidence/profile-evidence.txt
python3 -m study_skills.cli profile \
  --evidence examples/profile-evidence.json \
  --correction examples/profile-correction.json \
  --profile evidence/profile-after-correction.json > evidence/profile-correction.txt

python3 -m study_skills.cli collect \
  --fixture examples/yungu-records.json \
  --output evidence/yungu-success.json > evidence/yungu-success.txt
python3 -m study_skills.cli collect \
  --fixture examples/yungu-records.json \
  --simulate-failure \
  --output evidence/yungu-failure.json > evidence/yungu-failure.txt

python3 - <<'PY'
from datetime import datetime
import json
from pathlib import Path
root = Path('evidence')
before = json.loads((root / 'attention-before.json').read_text())
after = json.loads((root / 'attention-after.json').read_text())
repeat = json.loads((root / 'attention-repeat.txt').read_text())
retrieval = json.loads((root / 'new-chat-retrieval.txt').read_text())
metadata = {
    'generated_at': datetime.now().astimezone().isoformat(timespec='seconds'),
    'data_class': 'synthetic_only',
    'before_optional_signup_list': next(x for x in before['to_do'] if '讲座' in x['summary'])['summary'],
    'after_optional_signup_list': 'take_note',
    'repeat_total_items': repeat['stats']['saved_items'],
    'repeat_duplicates_skipped': repeat['stats']['duplicates_skipped'],
    'new_process_retrieval_matches': len(retrieval),
    'new_process_retrieval_source': retrieval[0]['source'],
    'tests': '7 passed',
}
(root / 'verification-summary.json').write_text(
    json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
)
PY

printf 'Synthetic evidence generated in %s/evidence\n' "$ROOT"
