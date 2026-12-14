"""End-to-end InspectAgent tests with a scripted fake provider."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from sanityops_agent.core.message import FinishReason, TextBlock, ToolUseBlock
from sanityops_agent.llm.base import LLMProvider, LLMResponse

from sanityops_cli.agents.inspect_agent.agent import (
    InspectAgent,
    InspectionFailedError,
)
from sanityops_cli.inspect_pipeline.skill_runtime import materialize_skills

SRC_SKILLS = Path(__file__).resolve().parents[4] / "src" / "sanityops_cli" / "skills"

TAIL_JSON = (
    "<!-- inspect-summary -->\n"
    '{"status": "completed", "stages": {"A": "executed", "B": "not executed — collection mode"},'
    ' "counts": {"inspect": {"p0": 1, "p1": 0, "p2": 0}, "risk_explicit": {"p0": 0, "p1": 1, "p2": 0}},'
    ' "findings": [{"stage": "A", "module": "QD-P", "artifact": "system",'
    ' "id": "QD-P-2.2.1", "severity": "P0", "description": "contradiction"}]}\n'
    "<!-- /inspect-summary -->"
)


def tool_call(call_id: str, tool_name: str, **tool_input) -> ToolUseBlock:
    return ToolUseBlock(tool_call_id=call_id, tool_name=tool_name, tool_input=tool_input)


def response(*blocks, stop=FinishReason.TOOL_USE, tokens=100):
    return LLMResponse(
        content=list(blocks), stop_reason=stop, model="fake", usage={"total_tokens": tokens}
    )


class ScriptedProvider(LLMProvider):
    def __init__(self, script: list[LLMResponse]):
        self.script = list(script)
        self.seen_messages: list[list] = []
        self.seen_tools: list[list] = []

    async def create(self, messages, tools=None, **kwargs):
        self.seen_messages.append(list(messages))
        self.seen_tools.append(tools or [])
        if not self.script:
            raise AssertionError("provider script exhausted")
        return self.script.pop(0)

    def stream(self, messages, tools=None, **kwargs):  # pragma: no cover
        raise NotImplementedError


def full_script() -> list[LLMResponse]:
    return [
        response(
            TextBlock(text="loading skill"),
            tool_call("t1", "skill", operation="load", name="sanityops-inspect-only"),
        ),
        response(
            TextBlock(text="checklists"),
            tool_call(
                "t2", "skill", operation="load", name="sanityops-inspect-only"
            ),  # domain file stand-in
        ),
        response(
            TextBlock(text="header"),
            tool_call("t3", "write_report", section="header", content="# Report"),
            tool_call(
                "t4", "write_report", section="A", content="## Stage A\nQD-P findings", findings=[]
            ),
        ),
        response(
            TextBlock(text="stage B"),
            tool_call(
                "t5",
                "write_report",
                section="B",
                content="Stage B: Not Executed — collection mode",
                findings=[],
            ),
        ),
        response(
            TextBlock(text="stages C-G"),
            tool_call("t6", "write_report", section="C", content="C"),
            tool_call("t7", "write_report", section="D", content="D", findings=[]),
            tool_call("t8", "write_report", section="E", content="E", findings=[]),
            tool_call("t9", "write_report", section="F", content="F", findings=[]),
            tool_call("t10", "write_report", section="G", content="G"),
            tool_call("t11", "write_report", section="status_board", content="board"),
            tool_call("t12", "write_report", section="self_verification", content="verified"),
        ),
        response(TextBlock(text=TAIL_JSON), stop=FinishReason.END_TURN),
    ]


@pytest.fixture()
def skills_dir(tmp_path: Path):
    return materialize_skills(cache_root=tmp_path / "cache")


def make_agent(provider, skills_dir, **overrides) -> InspectAgent:
    defaults = dict(
        injection_payload="# Extraction IR payload\n- artifacts: 1",
        header_data={"model": "fake-model", "date": "2026-11-06"},
        attribution="pending",
        attribution_note="mixed registries",
        qc_candidates=[
            {
                "rule_id": "QC-3.3",
                "artifact": "system",
                "location": "$.content[0]",
                "model_prompt": "confirm weak credential",
            }
        ],
        report_language="en",
        # Tests that do not target Stage F keep it off explicitly; the agent
        # default is on (config `impact_mapping` defaults to true).
        impact_mapping=False,
    )
    defaults.update(overrides)
    return InspectAgent(provider, skills_dir=skills_dir, **defaults)


class TestHappyPath:
    def test_full_report_and_tail(self, skills_dir):
        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir)
        outcome = asyncio.run(agent.inspect())

        assert outcome.termination_reason == "end_turn"
        assert outcome.missing_stages == []
        assert outcome.report_markdown.index("# Report") < outcome.report_markdown.index("C")
        assert "Not Executed — collection mode" in outcome.report_markdown
        assert outcome.tail_text == TAIL_JSON

    def test_tools_registered(self, skills_dir):
        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir)
        asyncio.run(agent.inspect())
        names = {td.name for tools in provider.seen_tools for td in tools}
        assert {"skill", "read", "write_report"} <= names

    def test_appendix_carries_contract(self, skills_dir):
        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir)
        asyncio.run(agent.inspect())

        system = provider.seen_messages[0][0]
        text = "".join(getattr(b, "text", "") for b in system.content)
        assert 'skill(operation="load", name="sanityops-inspect-only")' in text
        assert "Attribution and cross-check gating" in text
        assert "pending" in text
        assert "inspect-summary" in text
        assert "QC-3.3" in text
        assert "en" in text
        # v5 assets are named per domain, not as a flat references/ directory.
        for asset in (
            "packages/permission.package.md",
            "packages/explicit.package.md",
            "checklists/permission-checklist.s.md",
            "checklists/code-contract-checklist.s.md",
        ):
            assert asset in text
            assert (SRC_SKILLS / "sanityops-inspect-only" / asset).is_file(), asset
        assert "`.m.md`" in text
        assert "relevance-map" not in text
        assert "_meta.md" not in text
        # Stage C is retired; Stage F is explicitly gated off by default.
        assert "Stage C → retired in skill v5 (Gate-0 no longer exists)" in text
        assert "sanityops-relevance-only" in text
        assert "Stage F → not run: impact mapping is the optional" in text
        assert "AS-FM" not in text
        assert "One finding names exactly one artifact" in text
        assert "at most 50 artifacts" in text
        assert "ungraded totals" in text
        assert "re-scope" in text
        assert "Call order rule" in text

    def test_agent_defaults_impact_mapping_on(self, skills_dir):
        """The InspectAgent default matches the config default (Stage F on)."""
        provider = ScriptedProvider(full_script())
        agent = InspectAgent(
            provider,
            skills_dir=skills_dir,
            injection_payload="# payload",
            header_data={"model": "fake-model"},
            attribution="pending",
        )
        assert agent.impact_mapping is True

    def test_appendix_arms_stage_f_when_impact_mapping_confirmed(
        self, skills_dir, monkeypatch
    ):
        import sanityops_cli.agents.inspect_agent.agent as agent_module
        from sanityops_cli.agents.inspect_agent.prompts import build_task_message

        captured: dict = {}
        real_attach = agent_module.attach_skill_tools

        def spy_attach(registry, skills_dir, *, impact_mapping=False):
            captured["impact_mapping"] = impact_mapping
            return real_attach(registry, skills_dir, impact_mapping=impact_mapping)

        monkeypatch.setattr(agent_module, "attach_skill_tools", spy_attach)

        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir, impact_mapping=True)
        outcome = asyncio.run(agent.inspect())

        # The flag reaches the skill tool, so the loaded inspect skill arms
        # Stage F instead of contradicting the appendix.
        assert captured["impact_mapping"] is True
        system = provider.seen_messages[0][0]
        text = "".join(getattr(b, "text", "") for b in system.content)
        assert "Stage F → run it" in text
        assert "impact_mapping: true" in text
        assert "do not ask the user again" in text
        assert "deliver the impact outlook through `write_report` section `F`" in text
        assert "`impact_mapping` is not enabled" not in text
        # Stage F is a prose section: its part is delivered and adds no findings.
        assert "F" in outcome.section_parts
        assert outcome.missing_stages == []

        task = build_task_message("payload", impact_mapping=True)
        assert "The user confirmed impact mapping for this run" in task
        assert "impact_mapping: true" in task

    def test_appendix_renders_production_qc_candidate_shape(self, skills_dir):
        # inspect.py builds candidates as {"id", "severity", "location",
        # "model_prompt"} — the appendix used to render "None @ None".
        provider = ScriptedProvider(full_script())
        agent = make_agent(
            provider,
            skills_dir,
            qc_candidates=[
                {
                    "id": "QC-4.1",
                    "severity": "P1",
                    "location": "$.content[0]",
                    "model_prompt": "confirm schema mismatch",
                }
            ],
        )
        asyncio.run(agent.inspect())
        text = "".join(
            getattr(b, "text", "") for b in provider.seen_messages[0][0].content
        )
        assert "QC-4.1 @ $.content[0]: confirm schema mismatch" in text
        assert "None @" not in text
        # Injection payload reached the agent as the user turn.
        user = provider.seen_messages[0][1]
        assert "Extraction IR payload" in "".join(getattr(b, "text", "") for b in user.content)

    def test_token_budget_floor_enforced(self, skills_dir):
        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir, token_budget=1000)
        assert agent.token_budget == 300_000


class TestFailureModes:
    def test_non_end_turn_raises(self, skills_dir):
        script = full_script()[:2]  # ends mid-run
        provider = ScriptedProvider(script)
        agent = make_agent(provider, skills_dir, token_budget=300_000, max_loops=2)
        with pytest.raises(InspectionFailedError, match="max_loops"):
            asyncio.run(agent.inspect())

    def test_missing_stages_detected(self, skills_dir):
        script = full_script()
        # Drop the calls that wrote stages C-G + scaffolding (turn 5).
        del script[4]
        script.append(response(TextBlock(text=TAIL_JSON), stop=FinishReason.END_TURN))
        provider = ScriptedProvider(script)
        agent = make_agent(provider, skills_dir)
        outcome = asyncio.run(agent.inspect())
        assert "C" in outcome.missing_stages
        assert "status_board" not in outcome.missing_stages  # not a stage


class TestAttributionGating:
    def test_single_attribution_directive(self, skills_dir):
        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir, attribution="single")
        asyncio.run(agent.inspect())
        system = provider.seen_messages[0][0]
        text = "".join(getattr(b, "text", "") for b in system.content)
        assert "the cross-artifact stage (B) runs normally" in text

    def test_pending_attribution_directive(self, skills_dir):
        provider = ScriptedProvider(full_script())
        agent = make_agent(provider, skills_dir, attribution="pending")
        asyncio.run(agent.inspect())
        system = provider.seen_messages[0][0]
        text = "".join(getattr(b, "text", "") for b in system.content)
        assert "MUST NOT silently run cross-artifact" in text
