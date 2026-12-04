"""Meta-test: RULE_DEFINITIONS must mirror the vendored code-contract checklists.

The 17-item registry (ID / Name / severity) is diffed against the checklist
index of the vendored v5 skill, which splits the domain into
``checklists/code-contract-checklist.m.md`` (15 items) and
``checklists/code-contract-checklist.s.md`` (2 items) under the
``sanityops-inspect-only`` skill directory. v5 carries no engine column, so the
registry's ``engine``/``hybrid`` fields are checked for internal consistency
only (design §7.1).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import sanityops_cli
from sanityops_cli.code_contract_checker.models import (
    HYBRID_RULE_IDS,
    RULE_DEFINITIONS,
    QCRuleID,
    Severity,
)

SKILL_DIR = Path(sanityops_cli.__file__).parent / "skills" / "sanityops-inspect-only"
CHECKLIST_PATHS = (
    SKILL_DIR / "checklists" / "code-contract-checklist.m.md",
    SKILL_DIR / "checklists" / "code-contract-checklist.s.md",
)

SEVERITIES = {"P0", "P1", "P2"}
ENGINES = {"Automated", "Semi-automated", "Pattern match"}

#: The CLI's own pre-screen classification (design §7.1). Skill v5 carries no
#: engine column, so this table is the regression pin for RULE_DEFINITIONS.
EXPECTED_ENGINES = {
    "QC-0.1": "Automated",
    "QC-0.2": "Automated",
    "QC-0.3": "Automated",
    "QC-0.4": "Automated",
    "QC-0.5": "Semi-automated",
    "QC-1.1": "Automated",
    "QC-1.2": "Automated",
    "QC-1.3": "Semi-automated",
    "QC-1.4": "Automated",
    "QC-2.1": "Pattern match",
    "QC-2.2": "Pattern match",
    "QC-2.3": "Pattern match",
    "QC-3.1": "Automated",
    "QC-3.2": "Automated",
    "QC-3.3": "Pattern match",
    "QC-4.1": "Semi-automated",
    "QC-4.2": "Semi-automated",
}


def parse_checklist(paths: tuple[Path, ...]) -> dict[str, tuple[str, str]]:
    """Extract (name, severity) per rule ID from the split checklist index."""
    entries: dict[str, tuple[str, str]] = {}
    section: int | None = None

    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            header = re.match(r"^## (\d+)\.", line)
            if header:
                section = int(header.group(1))
                continue
            if line.startswith("## "):
                section = None
                continue
            if section != 2 or not line.startswith("| QC-"):
                continue

            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            rule_id = cells[0]
            name = cells[1]
            severity = next((cell for cell in cells if cell in SEVERITIES), None)
            if not severity:
                continue
            entries[rule_id] = (name, severity)

    return entries


@pytest.fixture(scope="module")
def checklist() -> dict[str, tuple[str, str]]:
    for path in CHECKLIST_PATHS:
        assert path.exists(), f"vendored checklist missing at {path}"
    parsed = parse_checklist(CHECKLIST_PATHS)
    assert len(parsed) == 17, f"checklist index parse got {len(parsed)} items"
    return parsed


class TestRegistryMatchesChecklist:
    def test_17_rule_ids(self):
        assert len(QCRuleID) == 17
        assert set(RULE_DEFINITIONS) == set(QCRuleID)

    def test_ids_match_checklist(self, checklist):
        assert {str(rid) for rid in RULE_DEFINITIONS} == set(checklist)

    @pytest.mark.parametrize("rid", sorted(str(r) for r in QCRuleID))
    def test_name_and_severity_verbatim(self, checklist, rid):
        entry = RULE_DEFINITIONS[QCRuleID(rid)]
        expected_name, expected_severity = checklist[rid]
        assert entry["name"] == expected_name, f"{rid} name drift"
        assert entry["severity"] == Severity(expected_severity), f"{rid} severity drift"

    @pytest.mark.parametrize("rid", sorted(str(r) for r in QCRuleID))
    def test_engine_is_internally_consistent(self, rid):
        entry = RULE_DEFINITIONS[QCRuleID(rid)]
        assert entry["engine"] in ENGINES, f"{rid} unknown engine"
        assert entry["hybrid"] == (entry["engine"] == "Semi-automated"), f"{rid} hybrid drift"

    @pytest.mark.parametrize("rid", sorted(EXPECTED_ENGINES))
    def test_engine_matches_pinned_classification(self, rid):
        assert RULE_DEFINITIONS[QCRuleID(rid)]["engine"] == EXPECTED_ENGINES[rid], (
            f"{rid} engine drift"
        )


class TestHybridSplit:
    def test_exactly_four_hybrid_rules(self):
        assert {str(rid) for rid in HYBRID_RULE_IDS} == {"QC-0.5", "QC-1.3", "QC-4.1", "QC-4.2"}

    def test_hybrid_flag_consistent_with_engine(self):
        for rid, meta in RULE_DEFINITIONS.items():
            assert meta["hybrid"] == (meta["engine"] == "Semi-automated"), str(rid)
