"""Backlog guard (The Craft, chapter 05).

Copy to the project's `tests/test_plans.py` and configure:
- LAYOUT  "prefix" -> docs/plans/<area>-<outcome>.md   |  "subdir" -> docs/plans/<area>/<outcome>.md
- AREAS   the declared vocabulary of the product's domains (code parts and non-code: web, privacy, seo…)
- Fields  Status, Priority (P0–P3), Done when; Type optional (epic | feature | story; default feature);
          Agent: ready optional — set by the owner only, never on a blocked item (chapter 16, night shift)
- LEGACY  ids that code or commits already cite: grandfathered, checked only for Status/Done when if listed
          in LEGACY_ITEMS; never renamed (move the file, keep the name)
Skip this guard entirely when the backlog lives in GitHub Issues (chapter 05, rule 1).
Stdlib + pytest only.
"""
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]          # tests/ -> project root
PLANS = ROOT / "docs" / "plans"
LAYOUT = "prefix"                                           # or "subdir"
AREAS = ("web", "api", "data", "infra")                     # declare yours; unknown area = failing test
LEGACY = set()                                              # e.g. {"0064-broker-model.md"} — cited, kept
INDEX_FILES = {"AI_README.md", "README.md"}                 # maps of the backlog, not items

SLUG = r"(?=[a-z0-9-]*[a-z])[a-z0-9]+(?:-[a-z0-9]+)*"   # kebab-case with a word in it — not a bare counter
STATUS = re.compile(r"^Status:\s*(open|in progress \(\S.*\)|blocked \(\S.*\))\s*$", re.M)
DONE_WHEN = re.compile(r"^Done when:", re.M)
PRIORITY = re.compile(r"^Priority:\s*P[0-3]\s*$", re.M)
TYPE = re.compile(r"^Type:\s*(?P<type>\S+)", re.M)                # optional; default: feature


def items() -> list[pathlib.Path]:
    found = [p for p in PLANS.rglob("*.md") if p.name not in INDEX_FILES]
    return sorted(p for p in found if p.name not in LEGACY)


def area_of(path: pathlib.Path) -> str | None:
    rel = path.relative_to(PLANS).parts
    if LAYOUT == "subdir":
        return rel[0] if len(rel) == 2 and re.fullmatch(SLUG + r"\.md", rel[1]) else None
    match = re.fullmatch(r"(?P<area>[a-z0-9]+)-" + SLUG + r"\.md", rel[0]) if len(rel) == 1 else None
    return match["area"] if match else None


@pytest.mark.parametrize("path", items(), ids=lambda p: p.relative_to(PLANS).as_posix())
def test_item_is_addressed_by_a_declared_area(path):
    area = area_of(path)
    shape = "<area>/<outcome>.md" if LAYOUT == "subdir" else "<area>-<outcome>.md"
    assert area, f"{path.relative_to(PLANS)}: expected {shape} (kebab-case slug, no local counters)"
    assert area in AREAS, f"{path.relative_to(PLANS)}: area '{area}' not in AREAS — declare it or move the file"


@pytest.mark.parametrize("path", items(), ids=lambda p: p.relative_to(PLANS).as_posix())
def test_item_has_status_and_done_when(path):
    text = path.read_text(encoding="utf-8")
    assert STATUS.search(text), f"{path.name}: needs 'Status: open | in progress (<branch>) | blocked (<by what>)'"
    assert DONE_WHEN.search(text), f"{path.name}: needs 'Done when:' with acceptance criteria"
    assert PRIORITY.search(text), f"{path.name}: needs 'Priority: P0 | P1 | P2 | P3' (cost of delay)"
    kind = TYPE.search(text)
    assert not kind or kind["type"] in {"epic", "feature", "story"}, f"{path.name}: Type must be epic | feature | story"


def test_agent_ready_is_not_blocked():
    bad = [p.name for p in items()
           if re.search(r"^Agent:\s*ready", t := p.read_text(encoding="utf-8"), re.M) and re.search(r"^Status:\s*blocked", t, re.M)]
    assert not bad, f"an unattended agent cannot take blocked items: {bad}"


def test_at_most_three_in_progress():
    busy = [p.name for p in items() if re.search(r"^Status:\s*in progress", p.read_text(encoding="utf-8"), re.M)]
    assert len(busy) <= 3, f"WIP limit is 3 items in progress: {busy}"


def test_no_shared_list_and_no_stray_files():
    shared = [p for p in PLANS.rglob("*") if p.name.lower() in {"backlog.md", "todo.md"}]
    stray = [p for p in PLANS.rglob("*") if p.is_file() and p.suffix != ".md"]
    assert not shared, f"one file per item, not a shared list: {shared}"
    assert not stray, f"only items live here — move artifacts next to their scripts: {stray}"
