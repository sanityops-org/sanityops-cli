"""Tests for the write_report incremental assembly tool (design §6.3)."""

from __future__ import annotations

import asyncio

import pytest

from sanityops_cli.agents.inspect_agent.tools.write_report_tool import (
    _FINDING_SECTIONS,
    MAX_SECTION_CHARS,
    WriteReportTool,
)


def run(tool: WriteReportTool, **kwargs):
    return asyncio.run(tool.run(**kwargs))


class TestAssembly:
    def test_fixed_order_regardless_of_arrival(self):
        tool = WriteReportTool()
        run(tool, section="G", content="stage-g")
        run(tool, section="header", content="the-header")
        run(tool, section="A", content="stage-a")
        rendered = tool.render()
        assert rendered.index("the-header") < rendered.index("stage-a") < rendered.index("stage-g")

    def test_parts_appended_in_order(self):
        tool = WriteReportTool()
        run(tool, section="A", content="part-1")
        run(tool, section="A", content="part-2")
        rendered = tool.render()
        assert "part-1\n\npart-2" in rendered

    def test_replace_part_rewrites_last(self):
        tool = WriteReportTool()
        run(tool, section="G", content="draft")
        run(tool, section="G", content="reconciled", replace_part=True)
        rendered = tool.render()
        assert "reconciled" in rendered
        assert "draft" not in rendered
        assert tool.section_parts()["G"] == ["reconciled"]

    def test_replace_part_on_empty_section_appends(self):
        tool = WriteReportTool()
        run(tool, section="B", content="fresh", replace_part=True)
        assert tool.section_parts()["B"] == ["fresh"]


class TestValidation:
    def test_unknown_section_rejected(self):
        tool = WriteReportTool()
        result = run(tool, section="H", content="x")
        assert not result.success
        assert "section must be one of" in result.error

    def test_empty_content_rejected(self):
        tool = WriteReportTool()
        result = run(tool, section="A", content="")
        assert not result.success

    def test_oversized_content_rejected(self):
        tool = WriteReportTool()
        result = run(tool, section="A", content="x" * (MAX_SECTION_CHARS + 1))
        assert not result.success
        assert "split into parts" in result.error


class TestFindingsSchema:
    def test_finding_sections_are_a_b_d_e(self):
        # Stage F (impact mapping) is retired in skill v5: no AS-*/FM-* module.
        assert _FINDING_SECTIONS == frozenset({"A", "B", "D", "E"})

    def test_schema_requires_findings_only_for_finding_sections(self):
        tool = WriteReportTool(require_findings=True)
        schema = tool.parameters
        assert "findings" not in schema.get("required", [])
        conditional = schema["allOf"][0]
        assert set(conditional["if"]["properties"]["section"]["enum"]) == set(_FINDING_SECTIONS)
        assert conditional["then"] == {"required": ["findings"]}

    def test_schema_accepts_non_finding_sections_without_findings(self):
        # jsonschema ships with sanityops-agent 0.1.3, which CI resolves. On a
        # 0.1.2 environment the schema-level test skips while the structural
        # test above still runs.
        jsonschema = pytest.importorskip("jsonschema")
        schema = WriteReportTool(require_findings=True).parameters
        validator = jsonschema.Draft202012Validator(schema)
        for section in ("C", "F", "G", "header", "status_board"):
            assert not list(validator.iter_errors({"section": section, "content": "x"}))
        for section in ("A", "B", "D", "E"):
            assert list(validator.iter_errors({"section": section, "content": "x"}))
        assert not list(
            validator.iter_errors({"section": "A", "content": "x", "findings": []})
        )

    def test_execute_enforces_findings_per_section(self):
        tool = WriteReportTool(require_findings=True)
        result = run(tool, section="A", content="a")
        assert not result.success
        assert "findings is required" in result.error
        assert run(tool, section="C", content="c").success


class TestStageCompleteness:
    def test_missing_stages_reported(self):
        tool = WriteReportTool()
        run(tool, section="header", content="h")
        run(tool, section="A", content="a")
        run(tool, section="C", content="c")
        assert tool.missing_stages() == ["B", "D", "E", "F", "G"]

    def test_all_stages_present(self):
        tool = WriteReportTool()
        for stage in "ABCDEFG":
            run(tool, section=stage, content=f"stage-{stage}")
        assert tool.missing_stages() == []

    def test_not_executed_part_counts(self):
        tool = WriteReportTool()
        run(tool, section="B", content="Stage B: Not Executed — collection mode")
        # A "Not Executed" part satisfies the stage gate; only B was written.
        assert tool.missing_stages() == ["A", "C", "D", "E", "F", "G"]
