"""Command-line entry points for manual runs and independent retrieval tests."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .attention_index import load_messages, run_attention, save_week
from .gbrain_ingestion import ingest_remember, retrieve
from .learner_profile import update_profile
from .yungu_classroom import collect_fixture, collect_https


def _print(data: object) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Study Skills Pack")
    sub = parser.add_subparsers(dest="command", required=True)

    attention = sub.add_parser("attention")
    attention.add_argument("--input", required=True)
    attention.add_argument("--output", required=True)
    attention.add_argument("--existing")
    attention.add_argument("--version", choices=["before", "improved"], default="improved")

    ingest = sub.add_parser("ingest")
    ingest.add_argument("--attention", required=True)
    ingest.add_argument("--store", required=True)

    find = sub.add_parser("retrieve")
    find.add_argument("--store", required=True)
    find.add_argument("--query", required=True)

    profile = sub.add_parser("profile")
    profile.add_argument("--evidence", required=True)
    profile.add_argument("--profile", required=True)
    profile.add_argument("--correction")

    collect = sub.add_parser("collect")
    collect.add_argument("--fixture")
    collect.add_argument("--output", required=True)
    collect.add_argument("--simulate-failure", action="store_true")

    args = parser.parse_args()
    if args.command == "attention":
        existing = json.loads(Path(args.existing).read_text(encoding="utf-8")) if args.existing else None
        result = run_attention(load_messages(args.input), existing=existing, version=args.version)
        save_week(result, args.output)
        _print(result)
    elif args.command == "ingest":
        attention_result = json.loads(Path(args.attention).read_text(encoding="utf-8"))
        _print(ingest_remember(attention_result, args.store))
    elif args.command == "retrieve":
        _print(retrieve(args.store, args.query))
    elif args.command == "profile":
        evidence = json.loads(Path(args.evidence).read_text(encoding="utf-8"))
        correction = json.loads(Path(args.correction).read_text(encoding="utf-8")) if args.correction else None
        _print(update_profile(evidence, args.profile, correction))
    elif args.command == "collect":
        result = collect_fixture(args.fixture, args.output, args.simulate_failure) if args.fixture else collect_https(args.output)
        _print(result)


if __name__ == "__main__":
    main()
