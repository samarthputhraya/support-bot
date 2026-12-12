"""Tests for openai_record.py: python -m unittest discover -s .github/live -p "test_*.py" """

import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from openai_record import FIRST_DAY, LAST_DAY, MODELS, append, outcome, said, should_record, table, write_table


class Refused(Exception):
    def __init__(self, status: int, body: object) -> None:
        super().__init__("refused")
        self.status_code = status
        self.body = body


class OpenAIRecordTest(unittest.TestCase):
    def test_records_both_models_only_inside_the_window_on_a_schedule_and_always_by_hand(self) -> None:
        self.assertEqual(MODELS, ("gpt-4o", "gpt-4o-2024-08-06", "gpt-4.1", "gpt-4.1-2025-04-14"))
        self.assertEqual(FIRST_DAY, date(2027, 1, 7))
        self.assertEqual(LAST_DAY, date(2027, 1, 21))
        self.assertTrue(should_record("schedule", date(2027, 1, 7)))
        self.assertTrue(should_record("schedule", date(2027, 1, 14)))
        self.assertTrue(should_record("schedule", date(2027, 1, 21)))
        self.assertFalse(should_record("schedule", date(2027, 1, 6)))
        self.assertFalse(should_record("schedule", date(2027, 1, 22)))
        self.assertFalse(should_record("schedule", date(2026, 12, 11)))
        self.assertTrue(should_record("workflow_dispatch", date(2026, 12, 10)))

    def test_an_answer_and_a_refusal_are_recorded_as_status_and_code_never_a_reply(self) -> None:
        self.assertEqual(outcome(lambda: None), {"answered": True, "status": 200, "error_type": None})

        # OpenAI's client: `body` is the error object itself.
        gone = {"message": "The model `gpt-4o` does not exist", "type": "invalid_request_error", "code": "model_not_found"}

        def refuse() -> None:
            raise Refused(404, gone)

        self.assertEqual(outcome(refuse), {"answered": False, "status": 404, "error_type": "model_not_found"})

        # Wrapped the way the raw API sends it, or with no code: the type.
        wrapped = {"error": {"message": "...", "type": "invalid_request_error", "code": None}}

        def refuse_wrapped() -> None:
            raise Refused(400, wrapped)

        self.assertEqual(outcome(refuse_wrapped), {"answered": False, "status": 400, "error_type": "invalid_request_error"})

        def broken() -> None:
            raise ConnectionError("no network")

        # No HTTP answer at all: said as such, with the exception's class, never its message.
        self.assertEqual(outcome(broken), {"answered": False, "status": None, "error_type": "ConnectionError"})

    def test_appends_one_line_per_model_with_the_run_that_made_it(self) -> None:
        path = Path(tempfile.mkdtemp()) / "openai-record.jsonl"
        env = {
            "GITHUB_RUN_ID": "1234",
            "GITHUB_SERVER_URL": "https://github.com",
            "GITHUB_REPOSITORY": "samarthputhraya/support-bot",
        }
        append(path, "2027-01-14T06:00:12Z", "gpt-4o", {"answered": True, "status": 200, "error_type": None}, env)
        append(path, "2027-01-15T06:00:09Z", "gpt-4o", {"answered": False, "status": 404, "error_type": "model_not_found"}, env)
        lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(
            lines[1],
            {
                "at": "2027-01-15T06:00:09Z",
                "model": "gpt-4o",
                "answered": False,
                "status": 404,
                "error_type": "model_not_found",
                "run_id": "1234",
                "run_url": "https://github.com/samarthputhraya/support-bot/actions/runs/1234",
            },
        )

    def test_a_run_outside_github_names_no_run(self) -> None:
        path = Path(tempfile.mkdtemp()) / "openai-record.jsonl"
        append(path, "2026-12-10T18:00:00Z", "gpt-4.1", {"answered": True, "status": 200, "error_type": None}, {})
        line = json.loads(path.read_text(encoding="utf-8"))
        self.assertIsNone(line["run_id"])
        self.assertIsNone(line["run_url"])

    def test_says_what_happened_in_plain_words(self) -> None:
        self.assertEqual(said({"answered": True, "status": 200, "error_type": None}), "answered")
        self.assertEqual(
            said({"answered": False, "status": 404, "error_type": "model_not_found"}),
            "was refused (HTTP 404, model_not_found)",
        )
        self.assertEqual(
            said({"answered": False, "status": None, "error_type": "ConnectionError"}),
            "couldn't be reached (ConnectionError)",
        )



class OpenAIRecordTableTest(unittest.TestCase):
    def test_one_row_per_line_oldest_first(self) -> None:
        lines = [
            {"at": "2027-01-13T09:00:01Z", "model": "gpt-4o", "answered": True, "status": 200, "error_type": None,
             "run_id": "1", "run_url": "https://github.com/o/r/actions/runs/1"},
            {"at": "2027-01-14T21:00:02Z", "model": "gpt-4o-2024-08-06", "answered": False, "status": 404,
             "error_type": "model_not_found", "run_id": None, "run_url": None},
        ]
        rows = [row for row in table(lines).splitlines() if row.startswith("| 2027")]
        self.assertEqual(
            rows,
            [
                "| 2027-01-13 09:00:01 | `gpt-4o` | yes | 200 |  | [1](https://github.com/o/r/actions/runs/1) |",
                "| 2027-01-14 21:00:02 | `gpt-4o-2024-08-06` | no | 404 | model_not_found | by hand |",
            ],
        )

    def test_a_network_failure_has_no_status(self) -> None:
        line = {"at": "2027-01-15T09:00:00Z", "model": "gpt-4.1", "answered": False, "status": None,
                "error_type": "APIConnectionError", "run_id": None, "run_url": None}
        self.assertIn("| `gpt-4.1` | no | none | APIConnectionError |", table([line]))

    def test_the_table_is_written_from_the_whole_record(self) -> None:
        folder = Path(tempfile.mkdtemp())
        record, out = folder / "r.jsonl", folder / "r.md"
        append(record, "2026-12-10T17:57:09Z", "gpt-4o", {"answered": True, "status": 200, "error_type": None}, {})
        append(record, "2026-12-10T17:57:10Z", "gpt-4.1", {"answered": True, "status": 200, "error_type": None}, {})
        write_table(record, out)
        text = out.read_text(encoding="utf-8")
        self.assertEqual(text.count("| 2026-12-10"), 2)
        self.assertTrue(text.startswith("# OpenAI record"))


if __name__ == "__main__":
    unittest.main()
