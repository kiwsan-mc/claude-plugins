#!/usr/bin/env python3
"""Fail when an old (pre-migration) tool name is used as a callable tool.

The baseline is the pre-migration commit e275c01, where every tool was a
Postgres `mcg-toolbox-pg` tool (`sales_agent`, `max_sold_date`, `pg_describe_table`,
the fixed `dashboard_*` / `top_*` / `dim_*` tools, ...). Those names no longer
exist on the `mcg-sales-out-agent` server. A skill that still calls one is
broken: the call resolves to nothing, or the model invents behaviour for a tool
that is not there.

The list of old names and their replacement is in `old_tool_names.json`, derived
from the baseline commit (see that file's `method` field). This checker reads
the fixture rather than a hardcoded subset, so a newly discovered old name is
enforced the moment it is added to the fixture.

Rules
  1. An old name in a `tools:` frontmatter list is always a violation.
  2. An old name anywhere else in a SKILL.md (prompt, example, prose) is a
     violation unless the file or the line is marked historical.
  3. The old server prefix `mcp__plugin_mcg-sales-agent_mcg-toolbox-pg__` is
     always a violation.
  4. `describe_table_synapse` must not appear in a `tools:` list: it exists but
     its statement is broken (A08 report 12, F-01).

Markers (for documentation files that must name the old tools)
  - file:  `<!-- tool-name-guard: historical -->` in the first 10 lines
  - line:  `<!-- historical -->` on the line

Usage
    python tool-name-guard/check_tool_names.py            # scan skills/
    python tool-name-guard/check_tool_names.py path ...   # scan files/dirs
Exit 1 on findings, 0 when clean.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "old_tool_names.json"
PLUGIN_ROOT = HERE.parent

FILE_MARKER = "<!-- tool-name-guard: historical -->"
LINE_MARKER = "<!-- historical -->"
BROKEN_TOOL = "describe_table_synapse"


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    token: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: [{self.rule}] {self.token}"


def load_fixture(path: Path = FIXTURE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def old_patterns(fixture: dict) -> list[tuple[str, re.Pattern[str]]]:
    """One word-boundary pattern per old name."""
    out = []
    for name in fixture["old_names"]:
        # (?<![\w]) / (?![\w]) keeps `sales_agent` from matching inside
        # `sales_agent_synapse`: `_` is a word character, so there is no boundary.
        out.append((name, re.compile(r"(?<![\w])" + re.escape(name) + r"(?![\w])")))
    return out


def split_frontmatter(text: str) -> tuple[list[str], int]:
    """Return (frontmatter lines, 1-based line number where the body starts)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return [], 1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], i + 2
    return [], 1


def tools_entries(frontmatter: list[str]) -> list[tuple[int, str]]:
    """Return (line offset within frontmatter, entry) for the tools: list."""
    entries: list[tuple[int, str]] = []
    in_tools = False
    for idx, line in enumerate(frontmatter):
        if re.match(r"^tools:\s*$", line):
            in_tools = True
            continue
        if in_tools:
            if re.match(r"^[A-Za-z_][\w-]*:", line):  # next top-level key
                in_tools = False
                continue
            m = re.match(r"^\s+-\s+(\S+)\s*$", line)
            if m:
                entries.append((idx, m.group(1)))
    return entries


def is_historical_file(text: str) -> bool:
    return FILE_MARKER in "\n".join(text.splitlines()[:10])


def scan_text(text: str, fixture: dict, path: str = "<text>") -> list[Finding]:
    findings: list[Finding] = []
    if is_historical_file(text):
        return findings

    frontmatter, body_start = split_frontmatter(text)
    patterns = old_patterns(fixture)
    old_prefix = fixture["server_prefix_old"]

    # Rule 1 + 4: the tools: list.
    for idx, entry in tools_entries(frontmatter):
        # frontmatter index 0 is file line 2 (line 1 is the opening ---)
        lineno = idx + 2
        bare = entry.split("__", 2)[-1] if entry.startswith("mcp__") else entry
        for name, pat in patterns:
            if pat.search(bare) or pat.search(entry):
                findings.append(Finding(path, lineno, "tools-list", entry))
                break
        if bare == BROKEN_TOOL:
            findings.append(Finding(path, lineno, "broken-tool-in-tools-list", entry))

    # Rule 2 + 3: the body, line by line.
    lines = text.splitlines()
    for i, line in enumerate(lines, start=1):
        if i < body_start:
            continue
        if LINE_MARKER in line:
            continue
        if old_prefix in line:
            findings.append(Finding(path, i, "old-server-prefix", old_prefix))
        for name, pat in patterns:
            if pat.search(line):
                findings.append(Finding(path, i, "old-tool-name", name))

    return findings


def iter_skill_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(p.rglob("SKILL.md")))
        elif p.is_file():
            files.append(p)
    return files


def scan_paths(paths: list[Path], fixture: dict) -> list[Finding]:
    findings: list[Finding] = []
    for f in iter_skill_files(paths):
        try:
            rel = f.resolve().relative_to(PLUGIN_ROOT)
        except ValueError:
            rel = f
        findings.extend(scan_text(f.read_text(encoding="utf-8"), fixture, str(rel)))
    return findings


def main(argv: list[str]) -> int:
    fixture = load_fixture()
    targets = [Path(a) for a in argv[1:]] or [PLUGIN_ROOT / "skills"]
    findings = scan_paths(targets, fixture)
    if not findings:
        print(f"clean: no old tool names in {len(iter_skill_files(targets))} file(s)")
        return 0
    print(f"{len(findings)} finding(s):")
    for f in findings:
        print(f"  {f}")
    print("\nReplace each old name with its mapped name from old_tool_names.json.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
