"""Vendor date watch: tells the repository's owner when a vendor moves a retirement date the Jira app announces.

Modelpin for Jira has no egress, so a judge's site announces the dates of the registry copy it shipped with
(apps/jira/src/domain/registry-data.ts, Modelpin 0.5.8's data). If OpenAI or Anthropic moved one of those dates, or
withdrew a deprecation, during judging, the sites would still say the old one (PLAN_TO_10, gap W4). This reads each
vendor's deprecations page once a day from the canary (.github/workflows/modelpin-canary.yml) and checks that every
watched model still has the date and the replacement the app says (for claude-sonnet-4-5, the page's own since 22 Dec
2026: see WATCHED). A difference exits 1, so GitHub emails the owner, who can ship a data-only update. It prints only the model, the date and the replacement, all public, and sends
nothing anywhere.
"""

from __future__ import annotations

import html
import re
import sys
import time
import urllib.request
from collections.abc import Callable, Iterable

OPENAI = "https://developers.openai.com/api/docs/deprecations"
ANTHROPIC = "https://platform.claude.com/docs/en/about-claude/model-deprecations"

# (page, model, the date as the page writes it, the replacement): the app's registry data and Add a model's
# suggestions (apps/jira/src/domain/added-copy.ts), as both pages gave them on 13 Dec 2026. On 22 Dec 2026 Anthropic's
# page named claude-sonnet-5-6 for claude-sonnet-4-5 (claude-sonnet-5-5 until 21 Dec), and "claude-opus-5-6 or
# claude-opus-5-5" for claude-opus-4-5. The app keeps claude-sonnet-5-5, dated: its registry was read 3 Dec and its live
# check names it Anthropic's replacement on 30 Nov 2026. So that row now guards the page's new pairing.
WATCHED: tuple[tuple[str, str, str, str], ...] = (
    (OPENAI, "gpt-4o", "Jan 14, 2027", "gpt-6-luna"),
    (OPENAI, "gpt-4.1", "Jan 14, 2027", "gpt-6-luna"),
    (OPENAI, "gpt-4o-mini", "Jan 14, 2027", "gpt-6-luna"),
    (OPENAI, "gpt-5.4-nano", "Apr 1, 2027", "gpt-6-luna"),
    (OPENAI, "gpt-5.1-2025-11-13", "Apr 1, 2027", "gpt-6.2-sol"),
    (ANTHROPIC, "claude-opus-4-5-20251101", "January 22, 2027", "claude-opus-5-5"),
    (ANTHROPIC, "claude-sonnet-4-5-20250929", "November 30, 2026", "claude-sonnet-5-6"),
)

Check = tuple[bool, str]
_ROW = re.compile(r"<tr\b.*?</tr>", re.S)
_CELL = re.compile(r"<t[dh]\b.*?</t[dh]>", re.S)
_TAG = re.compile(r"<[^>]+>")


def rows(page: str) -> list[list[str]]:
    """Every table row on the page, as the text of its cells."""
    return [
        [html.unescape(_TAG.sub("", cell)).strip() for cell in _CELL.findall(row)]
        for row in _ROW.findall(page)
    ]


def names(cell: str) -> list[str]:
    """A cell such as "gpt-4o, gpt-4o-2024-08-06" or "claude-opus-5-6 or claude-opus-5-5" as the model IDs it lists."""
    return [part.strip() for part in re.split(r",|\s+or\s+", cell)]


def check(page: str, model: str, date: str, replacement: str) -> Check:
    mine = [cells for cells in rows(page) if any(model in names(cell) for cell in cells)]
    if not mine:
        return False, f"{model}: not on the page any more; the app says {date}, replacement {replacement}"
    dated = any(cell == date for cells in mine for cell in cells)
    replaced = any(replacement in names(cell) for cells in mine for cell in cells)
    if dated and replaced:
        return True, f"{model}: {date}, replacement {replacement}, as watched"
    seen = sorted({cell for cells in mine for cell in cells if re.search(r"\b20\d\d\b", cell)})
    return False, f"{model}: the page no longer pairs it with {date} and {replacement} (dates now on its rows: {seen})"


def fetch(url: str, tries: int = 3, wait: float = 10.0) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "modelpin-date-watch"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read().decode("utf-8", errors="replace")
        except OSError:
            if attempt == tries - 1:
                raise
            time.sleep(wait)
    raise AssertionError("unreachable")


def watch(
    get: Callable[[str], str] = fetch, watched: Iterable[tuple[str, str, str, str]] = WATCHED
) -> list[Check]:
    pages: dict[str, str | None] = {}
    out: list[Check] = []
    for url, model, date, replacement in watched:
        if url not in pages:
            try:
                pages[url] = get(url)
            except OSError as err:
                pages[url] = None
                out.append((False, f"{url}: couldn't read it ({type(err).__name__})"))
        page = pages[url]
        if page is not None:
            out.append(check(page, model, date, replacement))
    return out


def main() -> int:
    results = watch()
    for ok, line in results:
        print(("ok    " if ok else "FAILED ") + line)
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
