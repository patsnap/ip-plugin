#!/usr/bin/env python3
from __future__ import annotations

import argparse
import contextlib
import os
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterator

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX fallback
    fcntl = None


def configure_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path: str | Path, value: Any) -> None:
    target_path = Path(path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{target_path.name}.",
        suffix=".tmp",
        dir=str(target_path.parent),
        text=True,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
            tmp_file.write(payload)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_name, target_path)
    except Exception:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp_name)
        raise


@contextlib.contextmanager
def state_file_lock(path: str | Path) -> Iterator[None]:
    state_path = Path(path)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = state_path.with_name(f"{state_path.name}.lock")
    with lock_path.open("a+", encoding="utf-8") as lock_file:
        if fcntl is not None:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if fcntl is not None:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def read_text_arg(text: str | None, text_file: str | None) -> str:
    if text_file:
        return Path(text_file).read_text(encoding="utf-8").strip()
    return (text or "").strip()


def default_state(task_id: str, tech_text: str, language: str) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "tech_text": tech_text,
        "language": language,
        "summary_result": {},
        "feature_extract_result": [],
        "keywords_extract_result": [],
        "search_results": {
            "semantic": [],
            "boolean": [],
            "paper": [],
            "website": [],
        },
        "candidate_patents": [],
        "feature_comparison_result": {"final_res": []},
        "novelty_review_with_suggestions_result": {},
        "raw_results": {},
        "search_queries": {},
        "step_durations_seconds": {},
        "failed_searches": [],
    }


def set_path(target: dict[str, Any], dotted_path: str, value: Any) -> None:
    parts = [part for part in dotted_path.split(".") if part]
    if not parts:
        raise ValueError("field path must not be empty")
    cursor: dict[str, Any] = target
    for part in parts[:-1]:
        current = cursor.get(part)
        if current is None:
            current = {}
            cursor[part] = current
        if not isinstance(current, dict):
            raise ValueError(f"cannot set {dotted_path}: {part} is not an object")
        cursor = current
    cursor[parts[-1]] = value


def cmd_init(args: argparse.Namespace) -> None:
    tech_text = read_text_arg(args.text, args.text_file)
    state = default_state(args.task_id, tech_text, args.language)
    with state_file_lock(args.state):
        write_json(args.state, state)
    print(args.state)


def cmd_set(args: argparse.Namespace) -> None:
    state_path = Path(args.state)
    value = read_json(args.value)
    with state_file_lock(state_path):
        state = read_json(state_path) if state_path.exists() else {}
        if not isinstance(state, dict):
            raise ValueError(f"{state_path} must contain a JSON object")
        set_path(state, args.field, value)
        write_json(state_path, state)
    print(args.state)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create or update Novelty Search workflow_state.json with simple JSON-file inputs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="create a minimal workflow_state.json")
    init_parser.add_argument("state", help="path to workflow_state.json")
    init_parser.add_argument("--task-id", required=True)
    init_parser.add_argument("--language", default="CN", choices=["CN", "EN"])
    text_group = init_parser.add_mutually_exclusive_group()
    text_group.add_argument("--text")
    text_group.add_argument("--text-file")
    init_parser.set_defaults(func=cmd_init)

    set_parser = subparsers.add_parser("set", help="set a top-level or dotted field from a JSON file")
    set_parser.add_argument("state", help="path to workflow_state.json")
    set_parser.add_argument("field", help="field name or dotted path, e.g. search_results.semantic")
    set_parser.add_argument("value", help="JSON file whose parsed value will be written")
    set_parser.set_defaults(func=cmd_set)

    return parser


def main() -> int:
    configure_stdout()
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
