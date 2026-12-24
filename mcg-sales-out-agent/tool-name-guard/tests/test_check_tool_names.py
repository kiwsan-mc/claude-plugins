#!/usr/bin/env python3
"""Tests for the old-tool-name guard.

Two layers:
  - unit tests on synthetic text (the scanner's rules);
  - repo tests on the plugin's actual SKILL.md files, and a baseline-parity test
    that re-extracts the old names from the pre-migration commit so the fixture
    cannot silently shrink.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE.parent
PLUGIN_ROOT = GUARD.parent
sys.path.insert(0, str(GUARD))

import check_tool_names as guard  # noqa: E402

FIXTURE = guard.load_fixture()


class TestToolsList(unittest.TestCase):
    def test_flags_each_old_name_in_tools_list(self):
        for name in FIXTURE["old_names"]:
            text = f"---\nname: x\ntools:\n  - {name}\n---\nbody\n"
            findings = guard.scan_text(text, FIXTURE)
            self.assertTrue(
                any(f.rule == "tools-list" for f in findings),
                f"{name} not flagged in a tools: list",
            )

    def test_flags_old_name_with_mcp_prefix_in_tools_list(self):
        text = (
            "---\nname: x\ntools:\n  - "
            "mcp__plugin_mcg-sales-agent_mcg-toolbox-pg__sales_agent\n---\n"
        )
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.rule == "tools-list" for f in findings))

    def test_new_names_are_clean(self):
        text = (
            "---\nname: x\ntools:\n"
            "  - mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__sales_agent_synapse\n"
            "  - mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__dim_branch_list_synapse\n"
            "  - AskUserQuestion\n---\nbody\n"
        )
        self.assertEqual(guard.scan_text(text, FIXTURE), [])

    def test_prefix_does_not_match_inside_new_name(self):
        # `sales_agent` must not match inside `sales_agent_synapse`.
        for old, new in [
            ("sales_agent", "sales_agent_synapse"),
            ("dim_branch_list", "dim_branch_list_synapse"),
            ("dim_product_summary", "dim_product_summary_synapse"),
        ]:
            text = f"---\nname: x\ntools:\n  - {new}\n---\ncall {new}()\n"
            self.assertEqual(guard.scan_text(text, FIXTURE), [], f"{old} leaked via {new}")

    def test_describe_table_synapse_not_in_tools_list(self):
        text = "---\nname: x\ntools:\n  - describe_table_synapse\n---\n"
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.rule == "broken-tool-in-tools-list" for f in findings))


class TestFactTools(unittest.TestCase):
    """A fact-based tool must never be callable from a Sales Out skill.

    The Sales Out answer is the snapshot (`ai.daily_sales_snapshot`). Every fact
    tool reads `ai.fact_sales_and_stock_daily`, a different population, so one in
    a `tools:` list lets the model answer with the wrong numbers.
    """

    def test_each_fact_tool_is_flagged_in_a_tools_list(self):
        for name in sorted(FIXTURE["fact_tools"]):
            text = f"---\nname: x\ntools:\n  - {name}\n---\nbody\n"
            findings = guard.scan_text(text, FIXTURE)
            self.assertTrue(
                any(f.rule == "fact-tool-in-tools-list" for f in findings),
                f"{name} not flagged in a tools: list",
            )

    def test_fact_tool_with_mcp_prefix_is_flagged(self):
        text = (
            "---\nname: x\ntools:\n  - mcp__plugin_mcg-sales-out-agent_"
            "mcg-sales-out-agent__dashboard_kpi_overall_synapse\n---\n"
        )
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.rule == "fact-tool-in-tools-list" for f in findings))

    def test_snapshot_and_dimension_tools_are_not_fact_tools(self):
        for name in [
            "sales_agent_synapse",
            "retail_sales_schema_cheatsheet_synapse",
            "search_columns_synapse",
            "dim_branch_list_synapse",
            "dim_product_list_synapse",
            "dim_channel_list_synapse",
            "dim_vendor_list_synapse",
            "dim_salesman_list_synapse",
            "dim_branch_summary_synapse",
            "dim_product_summary_synapse",
            "AskUserQuestion",
        ]:
            self.assertFalse(guard.is_fact_tool(name, FIXTURE), f"{name} wrongly a fact tool")

    def test_no_fact_tool_in_any_skill_tools_list(self):
        offenders = []
        for f in sorted((PLUGIN_ROOT / "skills").rglob("SKILL.md")):
            fm, _ = guard.split_frontmatter(f.read_text(encoding="utf-8"))
            for _, entry in guard.tools_entries(fm):
                if guard.is_fact_tool(entry, FIXTURE):
                    offenders.append(f"{f.parent.name}: {entry}")
        self.assertEqual(offenders, [], "fact-based tools still callable:\n" + "\n".join(offenders))

    def test_sales_out_skills_keep_the_raw_and_dim_tools(self):
        # Removing a fact tool must not remove the tools the answer needs.
        for f in sorted((PLUGIN_ROOT / "skills").rglob("SKILL.md")):
            fm, _ = guard.split_frontmatter(f.read_text(encoding="utf-8"))
            entries = {e.split("__", 2)[-1] for _, e in guard.tools_entries(fm)}
            self.assertIn("sales_agent_synapse", entries, f"{f.parent.name} lost the raw tool")
            self.assertIn("AskUserQuestion", entries, f"{f.parent.name} lost AskUserQuestion")

    def test_the_dashboard_and_anchor_tools_are_not_callable_anywhere(self):
        banned = {
            "dashboard_kpi_overall_synapse",
            "dashboard_by_channel_synapse",
            "max_sold_date_synapse",
        }
        for f in sorted((PLUGIN_ROOT / "skills").rglob("SKILL.md")):
            fm, _ = guard.split_frontmatter(f.read_text(encoding="utf-8"))
            entries = {e.split("__", 2)[-1] for _, e in guard.tools_entries(fm)}
            self.assertEqual(entries & banned, set(), f"{f.parent.name} still declares {entries & banned}")

    def test_fixture_matches_tool_table_map(self):
        """The fixture list is the map's list, so it cannot drift from the docs."""
        doc = (PLUGIN_ROOT / "skills/sales-agent/references/tool-table-map.md").read_text(
            encoding="utf-8"
        )
        documented = set()
        for line in doc.splitlines():
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 2 or "No — fact" not in cells[-1]:
                continue
            name = cells[0].strip("`* ")
            if name.endswith("_synapse"):
                documented.add(name)
        self.assertEqual(sorted(documented - set(FIXTURE["fact_tools"])), [],
                         "fact tools documented but not in the fixture")
        self.assertEqual(sorted(set(FIXTURE["fact_tools"]) - documented), [],
                         "fixture names the map does not mark as fact-based")

    def test_fact_tools_are_distinct_from_the_old_names(self):
        """A fact tool is a current name; it must not be in the pre-migration list."""
        self.assertEqual(set(FIXTURE["fact_tools"]) & set(FIXTURE["old_names"]), set())


class TestBody(unittest.TestCase):
    def test_flags_invocation_example(self):
        text = "---\nname: x\n---\nCall `max_sold_date(limit_rows=1)` first.\n"
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.token == "max_sold_date" for f in findings))

    def test_flags_prose_prompt(self):
        text = "---\nname: x\n---\nUse sales_agent to answer the question.\n"
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.token == "sales_agent" for f in findings))

    def test_flags_old_server_prefix(self):
        text = (
            "---\nname: x\n---\n"
            "mcp__plugin_mcg-sales-agent_mcg-toolbox-pg__top_products\n"
        )
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.rule == "old-server-prefix" for f in findings))

    def test_line_marker_exempts_the_line(self):
        text = (
            "---\nname: x\n---\n"
            "retired: sales_agent <!-- historical -->\n"
        )
        self.assertEqual(guard.scan_text(text, FIXTURE), [])

    def test_file_marker_exempts_the_file(self):
        text = (
            "<!-- tool-name-guard: historical -->\n"
            "# map\nsales_agent -> sales_agent_synapse\nmax_sold_date -> max_sold_date_synapse\n"
        )
        self.assertEqual(guard.scan_text(text, FIXTURE), [])

    def test_marker_must_be_near_the_top(self):
        text = ("---\nname: x\n---\n" + "\n" * 12 +
                "<!-- tool-name-guard: historical -->\nsales_agent\n")
        findings = guard.scan_text(text, FIXTURE)
        self.assertTrue(any(f.token == "sales_agent" for f in findings))


class TestFixture(unittest.TestCase):
    def test_every_old_name_has_a_mapping_entry(self):
        for name in FIXTURE["old_names"]:
            self.assertIn(name, FIXTURE["maps"], f"{name} missing from maps")

    def test_mapping_keys_equal_old_names(self):
        self.assertEqual(sorted(FIXTURE["maps"]), sorted(FIXTURE["old_names"]))

    def test_empty_mappings_are_declared_removed(self):
        for name, targets in FIXTURE["maps"].items():
            if not targets:
                self.assertIn(name, FIXTURE["removed"], f"{name} has no target and no reason")

    def test_non_empty_targets_are_synapse_tools(self):
        for name, targets in FIXTURE["maps"].items():
            for t in targets:
                self.assertTrue(t.endswith("_synapse"), f"{name} -> {t} is not a _synapse name")

    def test_server_prefixes(self):
        self.assertEqual(
            FIXTURE["server_prefix_new"],
            "mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__",
        )
        self.assertEqual(
            FIXTURE["server_prefix_old"],
            "mcp__plugin_mcg-sales-agent_mcg-toolbox-pg__",
        )


class TestRealSkills(unittest.TestCase):
    def test_no_old_tool_name_in_any_skill(self):
        findings = guard.scan_paths([PLUGIN_ROOT / "skills"], FIXTURE)
        self.assertEqual(
            findings,
            [],
            "old tool names in skills:\n" + "\n".join(str(f) for f in findings),
        )

    def test_sales_agent_has_no_old_name_at_all(self):
        # The mother skill carries the rules; it must not need a historical
        # marker, because a model loading it would copy the old name.
        text = (PLUGIN_ROOT / "skills/sales-agent/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(guard.scan_text(text, FIXTURE, "sales-agent/SKILL.md"), [])

    def test_every_skill_frontmatter_tools_list_uses_current_names(self):
        for f in sorted((PLUGIN_ROOT / "skills").rglob("SKILL.md")):
            text = f.read_text(encoding="utf-8")
            fm, _ = guard.split_frontmatter(text)
            for _, entry in guard.tools_entries(fm):
                bare = entry.split("__", 2)[-1] if entry.startswith("mcp__") else entry
                if bare == "AskUserQuestion":
                    continue
                self.assertTrue(
                    bare.endswith("_synapse"),
                    f"{f.name}: {entry} is not a _synapse tool",
                )


class TestSalesOutSource(unittest.TestCase):
    """Sales Out must be the snapshot, and the cost caveat must be present."""

    def test_sales_out_files_use_the_snapshot(self):
        findings = guard.scan_source(PLUGIN_ROOT, guard.SALES_OUT_FILES)
        self.assertEqual(
            findings, [],
            "fact table/column in a Sales Out template:\n"
            + "\n".join(str(f) for f in findings),
        )

    def test_fact_table_in_a_sql_block_is_flagged(self):
        text = "```sql\nSELECT 1 FROM ai.fact_sales_and_stock_daily\n```\n"
        # scan_source reads files; exercise the same pattern through a temp file
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text(text, encoding="utf-8")
            findings = guard.scan_source(root, ["x.md"])
        self.assertTrue(any(f.rule == "fact-table-in-sales-out-sql" for f in findings))

    def test_fact_column_in_a_sql_block_is_flagged(self):
        import tempfile
        text = "```sql\nSELECT SUM(Total_COGS) FROM ai.daily_sales_snapshot\n```\n"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text(text, encoding="utf-8")
            findings = guard.scan_source(root, ["x.md"])
        self.assertTrue(any(f.token == "Total_COGS" for f in findings))

    def test_dimension_key_is_not_flagged(self):
        import tempfile
        text = "```sql\nSELECT d.Branch_Code_Key FROM ai.dim_branch d\n```\n"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text(text, encoding="utf-8")
            findings = guard.scan_source(root, ["x.md"])
        self.assertEqual(findings, [])

    def test_extract_in_a_sql_block_is_flagged(self):
        import tempfile
        text = "```sql\nSELECT EXTRACT(YEAR FROM sold_date) FROM ai.daily_sales_snapshot\n```\n"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text(text, encoding="utf-8")
            findings = guard.scan_source(root, ["x.md"])
        self.assertTrue(any(f.rule == "extract-in-sales-out-sql" for f in findings))

    def test_limit_in_a_sql_block_is_flagged(self):
        import tempfile
        text = "```sql\nSELECT TOP 10 ns FROM ai.daily_sales_snapshot LIMIT 10\n```\n"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text(text, encoding="utf-8")
            findings = guard.scan_source(root, ["x.md"])
        self.assertTrue(any(f.rule == "limit-in-sales-out-sql" for f in findings))

    def test_a_comment_naming_the_anti_pattern_is_not_flagged(self):
        import tempfile
        text = (
            "```sql\n"
            "SELECT TOP (20) product FROM ai.daily_sales_snapshot\n"
            "-- T-SQL: use TOP in the SELECT list, never LIMIT 20\n"
            "```\n"
        )
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text(text, encoding="utf-8")
            findings = guard.scan_source(root, ["x.md"])
        self.assertEqual(findings, [])

    def test_sales_out_files_include_the_dashboard(self):
        self.assertIn("skills/sales-dashboard/SKILL.md", guard.SALES_OUT_FILES)

    def test_dashboard_sql_is_on_the_snapshot(self):
        text = (PLUGIN_ROOT / "skills/sales-dashboard/SKILL.md").read_text(encoding="utf-8")
        blocks = [b for _, b in guard._fenced_sql_blocks(text)]
        self.assertTrue(blocks, "dashboard has no SQL block")
        for block in blocks:
            self.assertIn("ai.daily_sales_snapshot", block)
            self.assertNotIn("ai.fact_sales_and_stock_daily", block)
        for token in ("DATEPART", "TOP (10)", "CAST("):
            self.assertIn(token, text)
        for bad in ("EXTRACT(", "LIMIT "):
            self.assertNotIn(bad, text.replace("never LIMIT ", ""))

    def test_cogs_caveat_is_present(self):
        findings = guard.scan_cogs_caveat(PLUGIN_ROOT, guard.SALES_OUT_FILES)
        self.assertEqual(findings, [], "missing cogs-NULL caveat")

    def test_missing_cogs_caveat_is_flagged(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "x.md").write_text("no caveat here", encoding="utf-8")
            findings = guard.scan_cogs_caveat(root, ["x.md"])
        self.assertTrue(any(f.rule == "missing-cogs-caveat" for f in findings))

    def test_sales_agent_does_not_declare_the_fact_anchor_tool(self):
        text = (PLUGIN_ROOT / "skills/sales-agent/SKILL.md").read_text(encoding="utf-8")
        fm, _ = guard.split_frontmatter(text)
        entries = [e.split("__", 2)[-1] for _, e in guard.tools_entries(fm)]
        self.assertNotIn("max_sold_date_synapse", entries)

    def test_every_sibling_anchors_on_raw_max_sold_date(self):
        missing = []
        for f in sorted((PLUGIN_ROOT / "skills").glob("*/SKILL.md")):
            if f.parent.name == "sales-agent":
                continue
            text = f.read_text(encoding="utf-8")
            if "MAX(sold_date)" not in text:
                missing.append(f.parent.name)
            if "use directly from max_sold_date_synapse" in text:
                missing.append(f.parent.name + " (still points at the fact anchor)")
        self.assertEqual(missing, [], f"siblings without a snapshot anchor: {missing}")

    def test_every_sibling_has_the_source_banner(self):
        missing = []
        for f in sorted((PLUGIN_ROOT / "skills").glob("*/SKILL.md")):
            if f.parent.name == "sales-agent":
                continue
            if "SOURCE (2026-12-03): Sales Out = `ai.daily_sales_snapshot`" not in f.read_text(encoding="utf-8"):
                missing.append(f.parent.name)
        self.assertEqual(missing, [], f"siblings without the source banner: {missing}")


class TestBaselineParity(unittest.TestCase):
    """Re-extract the old names from the baseline commit.

    Skipped when the git history is unavailable (a source tarball, a shallow
    clone without the baseline). The checked-in fixture is the offline path.
    """

    @classmethod
    def setUpClass(cls):
        try:
            root = subprocess.check_output(
                ["git", "-C", str(PLUGIN_ROOT), "rev-parse", "--show-toplevel"],
                text=True, stderr=subprocess.DEVNULL,
            ).strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise unittest.SkipTest("not a git checkout")
        cls.repo = root
        cls.baseline = FIXTURE["baseline_commit"]
        try:
            subprocess.check_output(
                ["git", "-C", root, "cat-file", "-e", f"{cls.baseline}^{{commit}}"],
                stderr=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError:
            raise unittest.SkipTest(f"baseline commit {cls.baseline} not present")

    def _baseline_tools(self):
        files = subprocess.check_output(
            ["git", "-C", self.repo, "ls-tree", "-r", "--name-only",
             self.baseline, "mcg-sales-agent/skills"],
            text=True,
        ).split()
        names = set()
        for f in files:
            if not f.endswith("SKILL.md"):
                continue
            txt = subprocess.check_output(
                ["git", "-C", self.repo, "show", f"{self.baseline}:{f}"], text=True
            )
            body = re.match(r"^---\n(.*?)\n---", txt, re.S)
            self.assertIsNotNone(body, f"no frontmatter in {f}")
            for line in body.group(1).splitlines():
                m = re.match(r"^\s+-\s+(\S+)\s*$", line)
                if not m:
                    continue
                name = m.group(1)
                if name.startswith("mcp__"):
                    name = name.split("__", 2)[-1]
                names.add(name)
        return names

    def test_fixture_covers_every_baseline_tool_name(self):
        baseline = self._baseline_tools()
        accounted = (
            set(FIXTURE["old_names"])
            | set(FIXTURE["already_current"])
            | set(FIXTURE["not_mcp"])
        )
        self.assertEqual(
            sorted(baseline - accounted),
            [],
            "baseline tool names missing from the fixture",
        )

    def test_no_baseline_name_is_silently_dropped(self):
        baseline = self._baseline_tools()
        known = (
            set(FIXTURE["old_names"])
            | set(FIXTURE["already_current"])
            | set(FIXTURE["not_mcp"])
        ) - set(FIXTURE["prose_only_old"])
        self.assertEqual(sorted(known - baseline), [], "fixture names not in the baseline")


if __name__ == "__main__":
    unittest.main(verbosity=2)
