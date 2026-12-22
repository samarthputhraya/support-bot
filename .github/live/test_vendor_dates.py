"""Tests for vendor_dates.py: python -m unittest discover -s .github/live -p "test_*.py" """

import unittest

from vendor_dates import ANTHROPIC, OPENAI, WATCHED, check, rows, watch

# The rows' shapes as the two pages had them on 13 Dec 2026 (Anthropic's replacements as of 22 Dec), cut to the watched
# models and one neighbour.
OPENAI_PAGE = """
<table><tr><th>Shutdown date</th><th>Model / system</th><th>Status</th><th>Recommended replacement</th><th>Deprecated</th></tr>
<tr><td>Jan 14, 2027</td><td>gpt-4o, gpt-4o-2024-08-06, gpt-4o-2024-11-20</td><td>Deprecated</td><td>gpt-6-luna</td><td>Oct 14, 2026</td></tr>
<tr><td>Jan 14, 2027</td><td>gpt-4o-mini, gpt-4o-mini-2024-07-18</td><td>Deprecated</td><td>gpt-6-luna</td><td>Oct 14, 2026</td></tr>
<tr><td>Jan 14, 2027</td><td>gpt-4.1, gpt-4.1-2025-04-14</td><td>Deprecated</td><td>gpt-6-luna</td><td>Oct 14, 2026</td></tr>
<tr><td>Apr 1, 2027</td><td>gpt-5.4-nano, gpt-5.4-nano-2026-03-17</td><td>Deprecated</td><td>gpt-6-luna</td><td>Oct 1, 2026</td></tr>
<tr><td>Apr 1, 2027</td><td>gpt-5.1, gpt-5.1-2025-11-13</td><td>Deprecated</td><td>gpt-6.2-sol</td><td>Oct 1, 2026</td></tr>
<tr><td>Jun 6, 2025</td><td>gpt-4-32k</td><td>gpt-4o</td><td>Jun 6, 2024</td></tr>
</table>"""

ANTHROPIC_PAGE = """
<table><tr><th>API model name</th><th>Current state</th><th>Deprecated</th><th>Tentative retirement date</th></tr>
<tr><td><code>claude-opus-4-5-20251101</code></td><td>Deprecated</td><td>November 23, 2026</td><td>January 22, 2027</td></tr>
<tr><td><code>claude-sonnet-4-5-20250929</code></td><td>Retired</td><td>September 30, 2026</td><td>November 30, 2026</td></tr></table>
<table><tr><td>January 22, 2027</td><td>claude-opus-4-5-20251101</td><td>claude-opus-5-6 or claude-opus-5-5</td></tr>
<tr><td>November 30, 2026</td><td>claude-sonnet-4-5-20250929</td><td>claude-sonnet-5-6</td></tr></table>"""

PAGES = {OPENAI: OPENAI_PAGE, ANTHROPIC: ANTHROPIC_PAGE}


class VendorDates(unittest.TestCase):
    def test_every_watched_model_passes_on_the_pages_as_they_were(self) -> None:
        results = watch(PAGES.__getitem__)
        self.assertEqual(len(results), len(WATCHED))
        self.assertTrue(all(ok for ok, _ in results), results)

    def test_rows_strip_tags_and_entities(self) -> None:
        self.assertIn(["Jun 6, 2025", "gpt-4-32k", "gpt-4o", "Jun 6, 2024"], rows(OPENAI_PAGE))
        self.assertEqual(rows("<tr><td>a &amp; <b>b</b></td></tr>"), [["a & b"]])

    def test_a_moved_date_fails_and_names_the_new_one(self) -> None:
        moved = OPENAI_PAGE.replace(
            "<td>Jan 14, 2027</td><td>gpt-4o, gpt-4o-2024", "<td>Feb 11, 2027</td><td>gpt-4o, gpt-4o-2024"
        )
        ok, line = check(moved, "gpt-4o", "Jan 14, 2027", "gpt-6-luna")
        self.assertFalse(ok)
        self.assertIn("Feb 11, 2027", line)
        # gpt-4o-mini and gpt-4.1 keep their own rows, so they still pass.
        self.assertTrue(check(moved, "gpt-4o-mini", "Jan 14, 2027", "gpt-6-luna")[0])

    def test_a_new_replacement_fails(self) -> None:
        changed = OPENAI_PAGE.replace(
            "gpt-5.1-2025-11-13</td><td>Deprecated</td><td>gpt-6.2-sol", "gpt-5.1-2025-11-13</td><td>Deprecated</td><td>gpt-6.3-sol"
        )
        self.assertFalse(check(changed, "gpt-5.1-2025-11-13", "Apr 1, 2027", "gpt-6.2-sol")[0])

    def test_either_replacement_in_an_or_cell_counts(self) -> None:
        self.assertTrue(check(ANTHROPIC_PAGE, "claude-opus-4-5-20251101", "January 22, 2027", "claude-opus-5-5")[0])
        self.assertTrue(check(ANTHROPIC_PAGE, "claude-opus-4-5-20251101", "January 22, 2027", "claude-opus-5-6")[0])
        # The 21 Dec pairing no longer holds for claude-sonnet-4-5.
        self.assertFalse(check(ANTHROPIC_PAGE, "claude-sonnet-4-5-20250929", "November 30, 2026", "claude-sonnet-5-5")[0])

    def test_a_withdrawn_deprecation_fails(self) -> None:
        gone = ANTHROPIC_PAGE.replace("claude-opus-4-5-20251101", "claude-opus-4-1-20250805")
        ok, line = check(gone, "claude-opus-4-5-20251101", "January 22, 2027", "claude-opus-5-5")
        self.assertFalse(ok)
        self.assertIn("not on the page", line)

    def test_a_model_matches_only_its_own_id(self) -> None:
        # gpt-4o appears as gpt-4-32k's replacement and inside gpt-4o-mini's row; neither counts for gpt-4o.
        only_mini = OPENAI_PAGE.replace("<td>gpt-4o, gpt-4o-2024-08-06, gpt-4o-2024-11-20</td>", "<td>other</td>")
        ok, line = check(only_mini, "gpt-4o", "Jan 14, 2027", "gpt-6-luna")
        self.assertFalse(ok)
        self.assertIn("Jun 6, 2025", line)

    def test_an_unreadable_page_fails_its_models_once(self) -> None:
        def get(url: str) -> str:
            if url == OPENAI:
                raise TimeoutError("timed out")
            return ANTHROPIC_PAGE

        results = watch(get)
        failed = [line for ok, line in results if not ok]
        self.assertEqual(failed, [f"{OPENAI}: couldn't read it (TimeoutError)"])
        self.assertEqual(sum(ok for ok, _ in results), 2)


if __name__ == "__main__":
    unittest.main()
