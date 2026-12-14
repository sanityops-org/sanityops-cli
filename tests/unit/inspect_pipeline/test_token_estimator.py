"""Tests for CJK-aware token estimation (design §6.6)."""

from __future__ import annotations

from pathlib import Path

import pytest

from sanityops_cli.inspect_pipeline.token_estimator import (
    estimate_skill_reserve,
    estimate_tokens,
)

SKILLS = Path(__file__).resolve().parents[3] / "src" / "sanityops_cli" / "skills"
INSPECT = SKILLS / "sanityops-inspect-only"
RELEVANCE = SKILLS / "sanityops-relevance-only"
_ALWAYS = (
    "SKILL.md",
    "packages/permission.package.md",
    "checklists/permission-checklist.s.md",
    "checklists/permission-checklist.m.md",
    "packages/explicit.package.md",
    "checklists/explicit-checklist.s.md",
    "checklists/explicit-checklist.m.md",
    "packages/code.package.md",
    "checklists/code-contract-checklist.s.md",
    "checklists/code-contract-checklist.m.md",
)
_BY_TYPE = {
    "prompt": (
        "packages/prompt.package.md",
        "checklists/prompt-checklist.s.md",
        "checklists/prompt-checklist.m.md",
    ),
    "tool": (
        "packages/tool.package.md",
        "checklists/tool-checklist.s.md",
        "checklists/tool-checklist.m.md",
    ),
    "skill": (
        "packages/skill.package.md",
        "checklists/skill-checklist.s.md",
        "checklists/skill-checklist.m.md",
    ),
}


class TestEstimateTokens:
    def test_ascii_chars_per_4(self):
        assert estimate_tokens("a" * 40) == 10

    def test_cjk_char_is_one_token(self):
        assert estimate_tokens("测" * 10) == 10

    def test_mixed(self):
        # 20 CJK + 40 ASCII → 20 + 10 = 30 (chars/4 alone would say 15)
        text = "测" * 20 + "a" * 40
        assert estimate_tokens(text) == 30

    def test_empty(self):
        assert estimate_tokens("") == 0

    def test_cjk_not_underestimated_like_framework(self):
        text = "这是一个中文系统提示词，包含很多汉字。" * 10
        assert estimate_tokens(text) > len(text) // 4


def _measured_load(types: set[str]) -> int:
    paths = list(_ALWAYS)
    for t in sorted(types):
        paths.extend(_BY_TYPE.get(t, ()))
    if len(types & {"prompt", "tool", "skill"}) >= 2:
        paths.append("packages/cross.package.md")
        paths.append("checklists/cross-checklist.s.md")
        paths.append("checklists/cross-checklist.m.md")
    return sum(estimate_tokens((INSPECT / p).read_text(encoding="utf-8")) for p in paths)


@pytest.mark.parametrize(
    "types",
    [set(), {"prompt"}, {"tool"}, {"skill"}, {"prompt", "tool"}, {"prompt", "skill", "tool"}],
)
def test_reserve_covers_measured_reference_loads(types):
    """When the vendored files change, update ``estimate_skill_reserve`` too."""
    assert estimate_skill_reserve(types) >= _measured_load(types)


@pytest.mark.parametrize(
    "types",
    [set(), {"prompt"}, {"tool"}, {"skill"}, {"prompt", "tool"}, {"prompt", "skill", "tool"}],
)
def test_reserve_covers_measured_impact_mapping_load(types):
    """Stage F needs room for the relevance SKILL.md and mapping table."""
    relevance_load = sum(
        estimate_tokens((RELEVANCE / p).read_text(encoding="utf-8"))
        for p in ("SKILL.md", "references/relevance-map.md")
    )
    assert estimate_skill_reserve(
        types, include_impact_mapping=True
    ) >= _measured_load(types) + relevance_load
    assert estimate_skill_reserve(
        types, include_impact_mapping=True
    ) > estimate_skill_reserve(types)
