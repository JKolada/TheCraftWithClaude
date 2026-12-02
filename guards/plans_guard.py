"""Backlog guard (The Craft, chapter 05).

Copy to the project's `tests/test_plans.py`; declare AREAS — the products / parts of the system,
named exactly as in the repo (top-level directory, package, service). Enforces: one file per open
item named `<area>-<outcome>.md`, the area is declared, and every item carries `Status:` and
`Done when:`. In a repo with several products, point PLANS_DIRS at each product's `docs/plans/`.
Stdlib + pytest only.
"""
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]          # tests/ -> project root
PLANS_DIRS = (ROOT / "docs" / "plans",)
AREAS = ("web", "api", "data", "infra")                     # declare yours; unknown area = failing test
SKIPPED = {"AI_README.md", "README.md"}

NAME = re.compile(r"^(?P<area>[a-z0-9]+)-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
STATUS = re.compile(r"^Status:\s*(open|in progress \(\S.*\)|blocked \(\S.*\))\s*$", re.M)
DONE_WHEN = re.compile(r"^Done when:", re.M)


def items() -> list[pathlib.Path]:
    found = []
    for directory in PLANS_DIRS:
        found += [p for p in sorted(directory.glob("*.md")) if p.name not in SKIPPED]
    return found


@pytest.mark.parametrize("path", items(), ids=lambda p: p.name)
def test_name_is_area_and_outcome(path):
    match = NAME.match(path.name)
    assert match, f"{path.name}: expected <area>-<outcome>.md (kebab-case, no numbers as ids)"
    assert match["area"] in AREAS, f"{path.name}: area '{match['area']}' not in AREAS — declare it or rename"


@pytest.mark.parametrize("path", items(), ids=lambda p: p.name)
def test_item_has_status_and_done_when(path):
    text = path.read_text(encoding="utf-8")
    assert STATUS.search(text), f"{path.name}: needs 'Status: open | in progress (<branch>) | blocked (<by what>)'"
    assert DONE_WHEN.search(text), f"{path.name}: needs 'Done when:' with acceptance criteria"


def test_no_shared_backlog_file():
    shared = [p for d in PLANS_DIRS for p in d.glob("*") if p.name.lower() in {"backlog.md", "todo.md"}]
    assert not shared, f"one file per item, not a shared list: {shared}"
