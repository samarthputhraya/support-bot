"""Records, around 14 Jan 2027, whether OpenAI's API still serves gpt-4o and gpt-4.1.

OpenAI's deprecations page gave their snapshots "Jan 14, 2027" (read 20 Nov 2026), among them gpt-4o-2024-08-06 and
gpt-4.1-2025-04-14; the aliases gpt-4o and gpt-4.1 point at snapshots on it, so each is asked by alias and by its
snapshot, and the record shows which of them stops. From
.github/workflows/modelpin-openai-record.yml, each day from 7 to 21 Jan 2027 (UTC), and twice a day on 13 to 15 Jan,
this asks once per model, with at most 1 output token, and appends one line per model to openai-record.jsonl: when,
the model, whether it answered, the HTTP status and the error's code or type, and the run that asked. Never a reply,
a message or a key. The same kind of record as retirement-record.jsonl, which caught claude-sonnet-4-5-20250929
answering at 18:17:59Z on 30 Nov 2026 and refused with HTTP 404 at 19:45:15Z.

Outside the window a scheduled run records nothing; a run started by hand always records (a dated line before the
date shows the model still answering). If OpenAI moves the date, the record shows that too. After each run the whole
record is written again as a table, openai-record.md, for a person to read on GitHub.
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

MODELS = ("gpt-4o", "gpt-4o-2024-08-06", "gpt-4.1", "gpt-4.1-2025-04-14")
FIRST_DAY = date(2027, 1, 7)
LAST_DAY = date(2027, 1, 21)
RECORD = Path(__file__).resolve().parent / "openai-record.jsonl"
# The same lines as a table a person can read on GitHub, written again from the whole record after each run.
TABLE = Path(__file__).resolve().parent / "openai-record.md"


def should_record(event: str, today: date) -> bool:
    return event != "schedule" or FIRST_DAY <= today <= LAST_DAY


def outcome(ask: Callable[[], None]) -> dict[str, Any]:
    """`ask()` sends the one request. Only the status and the error's code or type are kept, never a reply or a
    message. OpenAI's client puts the error object itself in `body` (`code` such as model_not_found, and `type`)."""
    try:
        ask()
        return {"answered": True, "status": 200, "error_type": None}
    except Exception as error:  # noqa: BLE001 - every outcome is a fact to record
        status = getattr(error, "status_code", None)
        body = getattr(error, "body", None)
        detail = body.get("error", body) if isinstance(body, dict) else None
        kind = None
        if isinstance(detail, dict):
            kind = detail.get("code") if isinstance(detail.get("code"), str) else detail.get("type")
        return {
            "answered": False,
            "status": status if isinstance(status, int) else None,
            "error_type": kind if isinstance(kind, str) else type(error).__name__,
        }


def append(path: Path, at: str, model: str, result: Mapping[str, Any], env: Mapping[str, str]) -> None:
    run_id = env.get("GITHUB_RUN_ID") or None
    server = env.get("GITHUB_SERVER_URL")
    repository = env.get("GITHUB_REPOSITORY")
    run_url = f"{server}/{repository}/actions/runs/{run_id}" if run_id and server and repository else None
    line = {
        "at": at,
        "model": model,
        "answered": result["answered"],
        "status": result["status"],
        "error_type": result["error_type"],
        "run_id": run_id,
        "run_url": run_url,
    }
    with path.open("a", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(line) + "\n")


def table(lines: list[Mapping[str, Any]]) -> str:
    """The record as a Markdown table, oldest first, one row per request."""
    out = [
        "# OpenAI record: does the API still serve gpt-4o and gpt-4.1?",
        "",
        "One request per model, at most 1 output token, from `.github/workflows/modelpin-openai-record.yml`: each day",
        "from 7 to 21 Jan 2027 (UTC), twice a day on 13 to 15 Jan, and by hand before that. OpenAI's deprecations page",
        'gives these snapshots "Jan 14, 2027". Written from `openai-record.jsonl` after each run; never a reply or a key.',
        "",
        "| When (UTC) | Model | Answered | HTTP status | Error | Run |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for line in lines:
        when = str(line["at"]).replace("T", " ").replace("Z", "")
        run = f"[{line['run_id']}]({line['run_url']})" if line.get("run_url") else "by hand"
        status = line["status"] if line["status"] is not None else "none"
        error = line["error_type"] or ""
        answered = "yes" if line["answered"] else "no"
        out.append(f"| {when} | `{line['model']}` | {answered} | {status} | {error} | {run} |")
    return "\n".join(out) + "\n"


def write_table(record: Path = RECORD, path: Path = TABLE) -> None:
    lines = [json.loads(raw) for raw in record.read_text(encoding="utf-8").splitlines() if raw.strip()]
    path.write_text(table(lines), encoding="utf-8", newline="\n")


def said(result: Mapping[str, Any]) -> str:
    if result["answered"]:
        return "answered"
    if result["status"]:
        return f"was refused (HTTP {result['status']}, {result['error_type']})"
    return f"couldn't be reached ({result['error_type']})"


def main() -> int:
    now = datetime.now(UTC)
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    if not should_record(event, now.date()):
        print(f"Outside {FIRST_DAY} to {LAST_DAY} (UTC): nothing recorded.")
        return 0
    import openai

    client = openai.OpenAI()
    for model in MODELS:

        def ask(model: str = model) -> None:
            client.chat.completions.create(
                model=model, max_completion_tokens=1, messages=[{"role": "user", "content": "Hi"}]
            )

        result = outcome(ask)
        append(RECORD, datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), model, result, os.environ)
        print(f"{now:%Y-%m-%d}: a request for {model} {said(result)}. Recorded in .github/live/{RECORD.name}.")
    write_table()
    return 0


if __name__ == "__main__":
    sys.exit(main())
