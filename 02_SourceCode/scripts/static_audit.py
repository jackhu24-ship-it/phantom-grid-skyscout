#!/usr/bin/env python3
"""SkyScout maker-side static audit (Rule 291: static checks only, no formal PASS).

Runs syntax, JSON, hash, link, CJK, raw-data, size, secret-pattern and media
metadata checks against the event package. It does NOT execute the unit test
suite; independent execution, review and acceptance remain pending Antigravity.

Usage (from 02_SourceCode):
    python -X utf8 scripts/static_audit.py --log ..\\08_AuditReceipts\\static_checks.log
"""
from __future__ import annotations

import argparse
import ast
import csv
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import py_compile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_common as rc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "02_SourceCode"

EXPECTED_BUNDLE_SHA = "ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6"
EXPECTED_BUNDLE_BYTES = 4_861_670
EXPECTED_COVER_SHA = "ec071e1b6a6c678b14413e8b576194b9f85ecdf0b41152fb6a458092c349182d"
EXPECTED_COVER_BYTES = 239_050
EXPECTED_PDF_SHA = "55b5b02c415b1fc6f1069a4824fa46604ed23b36aabd3f5a350a97911dc7c875"
EXPECTED_PDF_BYTES = 1_202_060
EXPECTED_VIDEO_SHA = "6511f89f1e8d6fe0d081b7f9480816dd5db7097890277ed8fe2a3853e97ee65a"
EXPECTED_VIDEO_BYTES = 27_566_591
EXPECTED_VIDEO_DURATION = 161.433333
EXPECTED_VIDEO_FRAMES = 4_843
MAX_BYTES = 100_000_000  # stricter than 100 MiB

EXPECTED_ROWS = {
    "teams": 26,
    "utility": 78_052,
    "ability": 6_556,
    "operator_players": 80,
    "operator_cells": 1_737,
    "comps": 476,
    "team_rounds": 304,
    "players": 125,
}
EXPECTED_COUNTS = {
    "series": 82,
    "games": 196,
    "rounds": 4_017,
    "atlas_series": 82,
    "atlas_casts": 126_344,
    "operator_kills": 1_062,
    "operator_deaths": 885,
    "operator_kill_cells": 1_062,
    "operator_death_cells": 885,
}
QA_GATES = [
    "utility_rollup_matches_ability",
    "unknown_abilities",
    "comps_rounds_match_team_rounds",
    "operator_kill_cells_le_total",
    "operator_death_cells_le_total",
    "map_bounds_consistent",
    "atlas_series_have_casts",
]
EXPECTED_SCHEMA_KEYS = [
    "meta",
    "teams",
    "utility",
    "ability",
    "operator_players",
    "operator_cells",
    "comps",
    "team_rounds",
    "players",
]

REQUIRED_FILES = [
    "README.md",
    "match_manifest.yaml",
    "LICENSE",
    ".gitignore",
    "01_Specs/ARCHITECTURE_SPEC.md",
    "01_Specs/COMPETITION_NOTES.md",
    "01_Specs/01_system_topology.mmd",
    "01_Specs/02_sequence_flow.mmd",
    "01_Specs/03_state_machine.mmd",
    "01_Specs/04_security_boundary.mmd",
    "01_Specs/table1_resource_defense_matrix.csv",
    "02_SourceCode/README.md",
    "02_SourceCode/requirements.txt",
    "02_SourceCode/requirements-media.txt",
    "02_SourceCode/run.ps1",
    "02_SourceCode/serve.ps1",
    "02_SourceCode/.junie/guidelines.md",
    "02_SourceCode/skyscout/__init__.py",
    "02_SourceCode/skyscout/__main__.py",
    "02_SourceCode/skyscout/config.py",
    "02_SourceCode/skyscout/extract.py",
    "02_SourceCode/skyscout/aggregate.py",
    "02_SourceCode/skyscout/cli.py",
    "02_SourceCode/web/index.html",
    "02_SourceCode/web/style.css",
    "02_SourceCode/web/app.js",
    "02_SourceCode/web/data/aggregate.json",
    "02_SourceCode/web/data/aggregate.js",
    "02_SourceCode/tests/test_core.py",
    "02_SourceCode/scripts/build_cover.py",
    "02_SourceCode/scripts/build_slides.py",
    "02_SourceCode/scripts/build_video.py",
    "02_SourceCode/scripts/narration.json",
    "02_SourceCode/scripts/static_audit.py",
    "02_SourceCode/scripts/zip_audit.py",
    "02_SourceCode/scripts/build_release.py",
    "02_SourceCode/scripts/release_common.py",
    "03_CoverImage_16x9/cover_16x9.png",
    "04_Slides_PDF/slides.pdf",
    "04_Slides_PDF/SLIDES_NOTES.md",
    "05_DemoVideo_1440P/skyscout_demo_1440p.mp4",
    "05_DemoVideo_1440P/DEMO_VIDEO_NOTES.md",
    "06_LiveApp/LIVE_APP.md",
    "06_LiveApp/shot_utility_atlas.png",
    "06_LiveApp/shot_operator_profiler.png",
    "06_LiveApp/shot_comp_ledger.png",
    "06_LiveApp/shot_scouting_brief.png",
    "06_LiveApp/shot_method_evidence.png",
    "07_SubmissionPackage/METHODOLOGY_WRITEUP.md",
    "07_SubmissionPackage/TOOLING_EXPLANATION.md",
    "07_SubmissionPackage/AI_SHOWCASE.md",
    "07_SubmissionPackage/DEVPOST_FIELDS.md",
    "07_SubmissionPackage/SUBMISSION_CHECKLIST.md",
    "08_AuditReceipts/pipeline_run.json",
    "08_AuditReceipts/series_audit.json",
    "08_AuditReceipts/summary_stats.json",
    "09_ChaosReports/DATA_AND_ROBUSTNESS_AUDIT.md",
    "10_Releases/RELEASE_NOTES.md",
]

README_SECTIONS = [
    "## Overview",
    "## Key Features",
    "## Key Results",
    "## What SkyScout Is And Is Not",
    "## Architecture",
    "## How the Pipeline Works",
    "## Four Diagrams + One Table",
    "## Quick Start",
    "## Repository Structure (10-Drawer Standard)",
    "## Verification & Evidence",
    "## Security & Compliance",
    "## Known Limitations",
    "## Landing List (for Antigravity)",
    "## Static Check Record",
    "## Submission & Links",
    "## Roadmap",
    "## Credits",
]

TEXT_SUFFIXES = {
    ".md",
    ".yaml",
    ".yml",
    ".json",
    ".py",
    ".js",
    ".html",
    ".css",
    ".ps1",
    ".mmd",
    ".csv",
    ".txt",
    ".log",
}
TEXT_NAMES = {".gitignore", "LICENSE"}

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MERMAID_RE = re.compile(r"```mermaid\r?\n(.*?)\r?\n```", re.S)
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`]*`")


class Audit:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.ok = 0
        self.fail = 0
        self.skip = 0

    def raw(self, text: str = "") -> None:
        self.lines.append(text)

    def section(self, num: str, title: str) -> None:
        self.raw("")
        self.raw(f"[{num}] {title}")

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        status = "OK  " if ok else "FAIL"
        if ok:
            self.ok += 1
        else:
            self.fail += 1
        suffix = f" - {detail}" if detail else ""
        self.raw(f"  {status}  {name}{suffix}")

    def info(self, name: str, detail: str = "") -> None:
        suffix = f" - {detail}" if detail else ""
        self.raw(f"  INFO  {name}{suffix}")

    def skipped(self, name: str, detail: str = "") -> None:
        self.skip += 1
        suffix = f" - {detail}" if detail else ""
        self.raw(f"  SKIP  {name}{suffix}")


def normalize_text(text: str) -> str:
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines).strip()


def is_text_file(p: Path) -> bool:
    return p.suffix.lower() in TEXT_SUFFIXES or p.name in TEXT_NAMES


def run_static_audit() -> Audit:
    audit = Audit()
    audit.raw("SkyScout static audit (maker-side structural checks only; not formal acceptance)")
    audit.raw("Scope: Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 - SkyScout 0.1.0")
    audit.raw("Rule 291 notice: unit tests are NOT executed here; independent verification, publication and landing are pending Antigravity.")

    # ---------------------------------------------------------------- 01 layout
    audit.section("01", "Layout and 10 drawers")
    empty_drawers = []
    drawer_counts = []
    for d in rc.DRAWERS:
        base = ROOT / d
        files = rc.walk_files(base) if base.is_dir() else []
        files = list(files)
        drawer_counts.append(f"{d}={len(files)}")
        if not files:
            empty_drawers.append(d)
    audit.check(
        "10/10 drawers non-empty",
        len(empty_drawers) == 0,
        ", ".join(drawer_counts) if not empty_drawers else f"empty: {', '.join(empty_drawers)}",
    )
    missing = [rel for rel in REQUIRED_FILES if not (ROOT / rel).is_file()]
    audit.check(
        f"required files present ({len(REQUIRED_FILES)} checked)",
        len(missing) == 0,
        "none missing" if not missing else f"missing: {', '.join(missing[:8])}",
    )
    audit.info("JetBrains tooling evidence", "PENDING (account login, promo-code redemption and real tool use not performed; see 07_SubmissionPackage/TOOLING_EXPLANATION.md)")

    # ------------------------------------------------------- 02 python syntax
    audit.section("02", "Python syntax (py_compile)")
    py_files = sorted(
        p
        for p in SRC.rglob("*.py")
        if "__pycache__" not in p.parts
    )
    compiled = 0
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="skyscout_audit_") as td:
        tdir = Path(td)
        for i, p in enumerate(py_files):
            try:
                py_compile.compile(str(p), cfile=str(tdir / f"m{i}.pyc"), doraise=True)
                compiled += 1
            except py_compile.PyCompileError as exc:
                errors.append(f"{p.relative_to(ROOT).as_posix()}: {exc.msg.splitlines()[0]}")
    groups = {
        "skyscout": sum(1 for p in py_files if "skyscout" in p.parts),
        "tests": sum(1 for p in py_files if "tests" in p.parts),
        "scripts": sum(1 for p in py_files if "scripts" in p.parts),
    }
    audit.check(
        f"py_compile OK on {compiled}/{len(py_files)} files",
        compiled == len(py_files) and not errors,
        f"skyscout={groups['skyscout']}, tests={groups['tests']}, scripts={groups['scripts']}"
        if not errors
        else "; ".join(errors[:5]),
    )

    # ----------------------------------------------------------- 03 js syntax
    audit.section("03", "JavaScript syntax (node --check)")
    app_js = SRC / "web" / "app.js"
    try:
        proc = subprocess.run(
            ["node", "--check", str(app_js)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        node_ok = proc.returncode == 0
        node_detail = "web/app.js exit 0" if node_ok else (proc.stderr or proc.stdout).strip()[:240]
    except Exception as exc:  # noqa: BLE001
        node_ok = False
        node_detail = f"node unavailable or failed: {exc}"
    audit.check("node --check 02_SourceCode/web/app.js", node_ok, node_detail)

    # -------------------------------------------------- 04 bundle and receipts
    audit.section("04", "Data bundle, receipts and schema")
    agg_path = SRC / "web" / "data" / "aggregate.json"
    agg_bytes = agg_path.read_bytes()
    agg_sha = rc.sha256_bytes(agg_bytes)
    audit.check(
        "aggregate.json SHA-256 and size",
        agg_sha == EXPECTED_BUNDLE_SHA and len(agg_bytes) == EXPECTED_BUNDLE_BYTES,
        f"{len(agg_bytes):,} B, sha256 {agg_sha}",
    )
    agg = json.loads(agg_bytes.decode("utf-8"))
    js_text = (SRC / "web" / "data" / "aggregate.js").read_text(encoding="utf-8")
    js_ok = False
    js_detail = ""
    try:
        prefix = "window.SKYSCOUT_DATA = "
        if js_text.startswith(prefix):
            payload = js_text[len(prefix):].strip()
            if payload.endswith(";"):
                payload = payload[:-1]
            js_obj = json.loads(payload)
            js_ok = js_obj == agg
            js_detail = "wrapper payload equals aggregate.json" if js_ok else "payload differs from aggregate.json"
        else:
            js_detail = "unexpected aggregate.js prefix"
    except Exception as exc:  # noqa: BLE001
        js_detail = f"parse error: {exc}"
    audit.check("aggregate.js wrapper matches aggregate.json", js_ok, js_detail)

    audit.check(
        "aggregate.json schema keys and row counts",
        list(agg.keys()) == EXPECTED_SCHEMA_KEYS
        and all(isinstance(agg.get(k), list) and len(agg[k]) == n for k, n in EXPECTED_ROWS.items()),
        "keys=[meta,teams,utility,ability,operator_players,operator_cells,comps,team_rounds,players]; "
        + ", ".join(f"{k}={len(agg[k])}" for k, n in EXPECTED_ROWS.items()),
    )
    meta = agg["meta"]
    grid_ok = (
        meta.get("grid", {}).get("n") == 12
        and meta.get("grid", {}).get("sectors") == ["E", "NE", "N", "NW", "W", "SW", "S", "SE"]
        and meta.get("windows") == {"kill_s": 6.0, "death_s": 6.0, "damage_s": 3.0}
        and meta.get("thresholds") == {"min_setup_n": 5, "min_operator_rounds": 5}
    )
    audit.check(
        "bundle grid, windows and thresholds",
        grid_ok,
        "12x12 grid, 8 sectors from East CCW, 6s/6s/3s windows, gates 5 casts / 5 OP rounds",
    )
    qa = meta.get("qa", {})
    qa_ok = (
        meta.get("qa_all_ok") is True
        and list(qa.keys()) == QA_GATES
        and all(qa[g].get("ok") is True for g in QA_GATES)
    )
    audit.check(
        "bundle QA: qa_all_ok=true and 7/7 gates true",
        qa_ok,
        f"qa_all_ok={meta.get('qa_all_ok')}, gates={sum(1 for g in QA_GATES if qa.get(g, {}).get('ok') is True)}/7",
    )
    counts_ok = meta.get("counts") == EXPECTED_COUNTS
    audit.check(
        "bundle meta.counts match the delivered run",
        counts_ok,
        "82 series, 196 games, 4,017 rounds, 126,344 casts, 1,062 kills, 885 deaths",
    )

    receipt_dir = ROOT / "08_AuditReceipts"
    pipeline = json.loads((receipt_dir / "pipeline_run.json").read_text(encoding="utf-8"))
    pr_out = pipeline.get("output", {})
    audit.check(
        "pipeline_run.json parsed; output hash/size match aggregate.json",
        pr_out.get("sha256") == agg_sha
        and pr_out.get("bytes") == len(agg_bytes)
        and pr_out.get("file") == "aggregate.json",
        f"runtime_seconds={pipeline.get('runtime_seconds')}, output={pr_out.get('file')}",
    )
    pr_counts_ok = (
        pipeline.get("counts", {}).get("series") == 82
        and pipeline.get("counts", {}).get("games") == 196
        and pipeline.get("counts", {}).get("rounds") == 4_017
        and pipeline.get("counts", {}).get("atlas_casts") == 126_344
        and pipeline.get("scope", {}).get("processed_series") == 82
        and pipeline.get("scope", {}).get("requested_series") == 82
        and pipeline.get("qa_all_ok") is True
    )
    audit.check(
        "pipeline_run.json counts, scope and qa_all_ok",
        pr_counts_ok,
        f"runtime={pipeline.get('runtime_seconds')} s, series_rows={len(pipeline.get('series', []))}",
    )

    series_audit = json.loads((receipt_dir / "series_audit.json").read_text(encoding="utf-8"))
    sa_ok = (
        isinstance(series_audit, list)
        and len(series_audit) == 82
        and len({r["series_id"] for r in series_audit}) == 82
        and sum(r["rounds"] for r in series_audit) == 4_017
        and sum(r["rounds_resolved"] for r in series_audit) == 4_017
        and sum(r["dropped_abandoned_rounds"] for r in series_audit) == 16
        and sum(1 for r in series_audit if r["low_rate"]) == 0
        and sum(1 for r in series_audit if r["atlas_included"]) == 82
        and sum(r["supplement_rows"] for r in series_audit) == 135_844
        and sum(r["supplement_ok"] for r in series_audit) == 126_344
    )
    audit.check(
        "series_audit.json 82 rows consistent with totals",
        sa_ok,
        "rounds 4,017 == resolved 4,017; dropped 16; low_rate 0; atlas 82/82; supplement 126,344/135,844",
    )

    summary = json.loads((receipt_dir / "summary_stats.json").read_text(encoding="utf-8"))
    ss_ok = (
        summary.get("counts") == EXPECTED_COUNTS
        and summary.get("distinct_teams") == 26
        and summary.get("maps") == 12
        and summary.get("abilities") == 109
        and summary.get("op_rounds_total") == 1_527
        and summary.get("qa_all_ok") is True
        and summary.get("dropped_abandoned_rounds") == 16
    )
    audit.check(
        "summary_stats.json consistent (26 teams, 12 maps, 109 abilities, 1,527 OP rounds)",
        ss_ok,
        f"qa_all_ok={summary.get('qa_all_ok')}, op_rounds_total={summary.get('op_rounds_total')}",
    )

    narration = json.loads((SRC / "scripts" / "narration.json").read_text(encoding="utf-8"))
    audit.check(
        "narration.json parsed (9 English narration segments)",
        isinstance(narration, list) and len(narration) == 9 and all(isinstance(s, str) and s.strip() for s in narration),
        f"segments={len(narration) if isinstance(narration, list) else 'n/a'}",
    )

    # ---------------------------------------------------------- 05 unit tests
    audit.section("05", "Unit test inventory (not executed here)")
    tree = ast.parse((SRC / "tests" / "test_core.py").read_text(encoding="utf-8"))
    test_names = [
        node.name
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    ]
    audit.check(
        "test methods inventoried in tests/test_core.py",
        len(test_names) == 13,
        f"{len(test_names)} tests present; NOT executed by this static audit; formal run pending Antigravity",
    )

    # ------------------------------------------------- 06 markdown deliverables
    audit.section("06", "Markdown deliverables, diagrams and links")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    missing_sections = [h for h in README_SECTIONS if h not in readme]
    audit.check(
        "README.md required sections present",
        not missing_sections,
        f"{len(README_SECTIONS)} headings checked" if not missing_sections else f"missing: {', '.join(missing_sections[:5])}",
    )
    mermaid_blocks = MERMAID_RE.findall(readme)
    mmd_files = [
        ROOT / "01_Specs" / "01_system_topology.mmd",
        ROOT / "01_Specs" / "02_sequence_flow.mmd",
        ROOT / "01_Specs" / "03_state_machine.mmd",
        ROOT / "01_Specs" / "04_security_boundary.mmd",
    ]
    mermaid_ok = len(mermaid_blocks) == 4 and all(
        normalize_text(mermaid_blocks[i]) == normalize_text(mmd_files[i].read_text(encoding="utf-8"))
        for i in range(4)
    )
    audit.check(
        "README.md embeds 4 Mermaid diagrams matching 01_Specs/*.mmd",
        mermaid_ok,
        f"mermaid_blocks={len(mermaid_blocks)}; source files matched={sum(1 for i in range(min(4, len(mermaid_blocks))) if normalize_text(mermaid_blocks[i]) == normalize_text(mmd_files[i].read_text(encoding='utf-8')))}/4",
    )
    csv_rows = list(csv.reader(io.StringIO((ROOT / "01_Specs" / "table1_resource_defense_matrix.csv").read_text(encoding="utf-8"))))
    csv_data_rows = [r for r in csv_rows[1:] if r and any(c.strip() for c in r)]
    table_lines = [ln for ln in readme.splitlines() if ln.startswith("| ")]
    table1_rows = [ln for ln in table_lines if ("HOLDS (build-time)" in ln or "MEASURED" in ln)]
    table1_ok = (
        "**Table 1 - Resource defense matrix**" in readme
        and "| Resource / Risk | Defense Mechanism | Threshold | Verification | Status |" in readme
        and len(table1_rows) == len(csv_data_rows) == 12
    )
    audit.check(
        "README.md embeds Table 1 (resource defense matrix)",
        table1_ok,
        f"markdown_rows={len(table1_rows)}, csv_rows={len(csv_data_rows)}",
    )
    drawer_links_ok = all(f"]({d})" in readme for d in rc.DRAWERS)
    audit.check(
        "README.md links all 10 drawers",
        drawer_links_ok,
        f"{sum(1 for d in rc.DRAWERS if f']({d})' in readme)}/10 drawer links present",
    )
    cover_link_ok = "![SkyScout cover" in readme and "03_CoverImage_16x9/cover_16x9.png" in readme
    audit.check("README.md embeds the cover image link", cover_link_ok, "03_CoverImage_16x9/cover_16x9.png")
    links_ok_sections = all(s in readme for s in ("## Verification & Evidence", "## Security & Compliance", "## Submission & Links"))
    audit.check("README.md has verification, security and submission link sections", links_ok_sections)

    # The release archive under 10_Releases is audited separately by zip_audit.py;
    # keep this log deterministic before and after the archive exists.
    release_zip_rel = f"10_Releases/{rc.ZIP_NAME}"
    all_files = [
        p
        for p in rc.all_repo_files(ROOT)
        if p.relative_to(ROOT).as_posix() != release_zip_rel
    ]
    cjk_hits: list[tuple[str, int]] = []
    text_files_scanned = 0
    for p in all_files:
        if not is_text_file(p):
            continue
        text_files_scanned += 1
        text = p.read_text(encoding="utf-8", errors="replace")
        n = len(rc.CJK_RE.findall(text))
        if n:
            cjk_hits.append((p.relative_to(ROOT).as_posix(), n))
    audit.check(
        f"English deliverables CJK scan ({text_files_scanned} text files)",
        not cjk_hits,
        "0 CJK characters" if not cjk_hits else f"{sum(n for _, n in cjk_hits)} chars in {', '.join(r for r, _ in cjk_hits[:5])}",
    )

    md_files = [p for p in all_files if p.suffix.lower() == ".md"]
    links_checked = 0
    anchor_links = 0
    broken: list[str] = []
    for p in md_files:
        raw = p.read_text(encoding="utf-8")
        stripped = INLINE_CODE_RE.sub("", FENCE_RE.sub("", raw))
        for target in LINK_RE.findall(stripped):
            t = target.strip()
            if not t or t.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            if t.startswith("<") and t.endswith(">"):
                t = t[1:-1]
            if t.startswith("#"):
                anchor_links += 1
                continue
            t = t.split("#", 1)[0].strip()
            if not t:
                anchor_links += 1
                continue
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", t):
                continue
            links_checked += 1
            resolved = (p.parent / t).resolve()
            if not resolved.exists():
                broken.append(f"{p.relative_to(ROOT).as_posix()} -> {target}")
    audit.check(
        f"local Markdown links ({len(md_files)} files)",
        not broken,
        f"{links_checked} local links checked, 0 broken, {anchor_links} anchor links ignored"
        if not broken
        else f"broken: {'; '.join(broken[:5])}",
    )

    # ------------------------------------------- 07 raw-data/cache/size/secrets
    audit.section("07", "Raw-data, cache, size and secret scans")
    raw_hits: list[str] = []
    archive_outside: list[str] = []
    for p in all_files:
        rel = p.relative_to(ROOT).as_posix()
        suffix = p.suffix.lower()
        if suffix in rc.RAW_EXTENSIONS:
            raw_hits.append(rel)
        elif suffix in rc.ARCHIVE_EXTENSIONS:
            if not rel.startswith("10_Releases/"):
                archive_outside.append(rel)
            elif suffix != ".zip":
                archive_outside.append(rel)
    audit.check(
        f"raw-data extensions absent ({len(all_files)} repo files)",
        not raw_hits,
        "0 files with .zst/.zstd/.jsonl/.parquet/.feather/.sqlite*/.duckdb/.db"
        if not raw_hits
        else f"found: {', '.join(raw_hits[:5])}",
    )
    cache_dirs = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("__pycache__") if p.is_dir())
    cache_files = sorted(p.relative_to(ROOT).as_posix() for p in all_files if p.suffix.lower() in {".pyc", ".pyo"})
    audit.check(
        "no Python cache artifacts in repo",
        not cache_dirs and not cache_files,
        "0 __pycache__ directories, 0 .pyc files" if not cache_dirs and not cache_files else f"dirs={len(cache_dirs)}, files={len(cache_files)}",
    )
    audit.check(
        "no archives outside 10_Releases",
        not archive_outside,
        "0 archive files outside 10_Releases" if not archive_outside else f"found: {', '.join(archive_outside[:5])}",
    )
    dataset_dirs = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*")
        if p.is_dir() and p.name in {"stl-grid-data", "stl-hackathon-2026-grid-starter", "val-ability-supplements"}
    ]
    audit.check(
        "no local dataset mirror directories inside event tree",
        not dataset_dirs,
        "0 dataset directories" if not dataset_dirs else f"found: {', '.join(dataset_dirs[:5])}",
    )

    sizes = [(p.stat().st_size, p.relative_to(ROOT).as_posix()) for p in all_files]
    over = [(sz, rel) for sz, rel in sizes if sz >= MAX_BYTES]
    largest_sz, largest_rel = max(sizes) if sizes else (0, "none")
    audit.check(
        f"no file >= 100 MB ({len(sizes)} files scanned)",
        not over,
        f"largest: {largest_rel} ({largest_sz:,} B); 0 files >= {MAX_BYTES:,} B",
    )

    tokens, note = rc.load_promo_tokens()
    if tokens:
        token_hits: list[str] = []
        for p in all_files:
            if rc.contains_token(p.read_bytes(), tokens):
                token_hits.append(p.relative_to(ROOT).as_posix())
        audit.check(
            "JetBrains promo-code strings absent from repo files",
            not token_hits,
            f"{len(tokens)} external tokens checked against {len(all_files)} files; 0 matches"
            if not token_hits
            else f"matches in: {', '.join(token_hits[:5])}",
        )
    else:
        audit.skipped(
            "JetBrains promo-code string scan skipped",
            "external temp note not found on this machine; filename and .gitignore checks applied",
        )
    suspicious_names = [
        p.relative_to(ROOT).as_posix()
        for p in all_files
        if any(
            k in p.name.lower()
            for k in ("cloud9_jetbrains_codes", ".env", "secret", "credential")
        )
        or p.name.lower().endswith((".key", ".pem"))
    ]
    audit.check(
        "no secret-like or promo-code file names in repo",
        not suspicious_names,
        "0 matches" if not suspicious_names else f"found: {', '.join(suspicious_names[:5])}",
    )
    root_ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    src_ignore = (SRC / ".gitignore").read_text(encoding="utf-8")
    required_root_ignore = [
        "*.zst",
        "*.jsonl",
        "*.parquet",
        "*.sqlite",
        "*.duckdb",
        "stl-hackathon-2026-grid-starter/",
        "cloud9_jetbrains_codes*",
        "__pycache__",
    ]
    required_src_ignore = ["*.zst", "*.jsonl", "*.parquet", "*.sqlite", "*.duckdb", "cloud9_jetbrains_codes*"]
    ignore_ok = all(x in root_ignore for x in required_root_ignore) and all(x in src_ignore for x in required_src_ignore)
    audit.check(
        ".gitignore covers raw-data, cache and promo-code patterns",
        ignore_ok,
        "root and 02_SourceCode ignore rules verified",
    )

    # -------------------------------------------------------- 08 media metadata
    audit.section("08", "Media metadata")
    from PIL import Image  # noqa: E402

    cover_path = ROOT / "03_CoverImage_16x9" / "cover_16x9.png"
    with Image.open(cover_path) as im:
        cover_fmt, cover_size = im.format, im.size
    cover_sha = rc.sha256_file(cover_path)
    audit.check(
        "cover_16x9.png 1920x1080 PNG and hash",
        cover_fmt == "PNG"
        and cover_size == (1920, 1080)
        and cover_path.stat().st_size == EXPECTED_COVER_BYTES
        and cover_sha == EXPECTED_COVER_SHA,
        f"{cover_fmt} {cover_size[0]}x{cover_size[1]}, {cover_path.stat().st_size:,} B, sha256 {cover_sha}",
    )

    shots = sorted((ROOT / "06_LiveApp").glob("shot_*.png"))
    shot_dims = []
    for p in shots:
        with Image.open(p) as im:
            shot_dims.append((p.name, im.size))
    shots_ok = len(shots) == 5 and all(size == (1500, 940) for _, size in shot_dims)
    audit.check(
        "five live-app screenshots 1500x940 PNG",
        shots_ok,
        ", ".join(f"{n}={s[0]}x{s[1]}" for n, s in shot_dims),
    )

    import pymupdf  # noqa: E402

    pdf_path = ROOT / "04_Slides_PDF" / "slides.pdf"
    pdf_sha = rc.sha256_file(pdf_path)
    with pymupdf.open(str(pdf_path)) as doc:
        page_count = doc.page_count
        page_sizes = [(round(pg.rect.width, 2), round(pg.rect.height, 2)) for pg in doc]
    pdf_ok = (
        page_count == 9
        and all(abs(w - 768.0) < 0.5 and abs(h - 432.0) < 0.5 for w, h in page_sizes)
        and pdf_path.stat().st_size == EXPECTED_PDF_BYTES
        and pdf_sha == EXPECTED_PDF_SHA
    )
    audit.check(
        "slides.pdf 9 pages, 16:9 (768x432 pt) and hash",
        pdf_ok,
        f"pages={page_count}, page={page_sizes[0] if page_sizes else 'n/a'}, {pdf_path.stat().st_size:,} B, sha256 {pdf_sha}",
    )

    video_path = ROOT / "05_DemoVideo_1440P" / "skyscout_demo_1440p.mp4"
    video_sha = rc.sha256_file(video_path)
    v_ok = False
    v_detail = ""
    try:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-count_packets",
            "-show_entries",
            "format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_read_packets,sample_rate,channels,duration",
            "-of",
            "json",
            str(video_path),
        ]
        probe = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=True).stdout)
        streams = probe.get("streams", [])
        vstream = next((s for s in streams if s.get("codec_type") == "video"), {})
        astream = next((s for s in streams if s.get("codec_type") == "audio"), {})
        fmt = probe.get("format", {})
        dur = float(fmt.get("duration", 0.0))
        v_frames = int(vstream.get("nb_read_packets", 0))
        v_ok = (
            vstream.get("codec_name") == "h264"
            and vstream.get("width") == 2560
            and vstream.get("height") == 1440
            and vstream.get("r_frame_rate") == "30/1"
            and v_frames == EXPECTED_VIDEO_FRAMES
            and astream.get("codec_name") == "aac"
            and astream.get("sample_rate") == "44100"
            and astream.get("channels") == 2
            and abs(dur - EXPECTED_VIDEO_DURATION) < 0.05
            and dur <= 180.0
            and video_path.stat().st_size == EXPECTED_VIDEO_BYTES
            and video_sha == EXPECTED_VIDEO_SHA
        )
        v_detail = (
            f"{vstream.get('codec_name')} {vstream.get('width')}x{vstream.get('height')} "
            f"{vstream.get('r_frame_rate')} fps, packets={v_frames}, "
            f"{astream.get('codec_name')} {astream.get('sample_rate')} Hz {astream.get('channels')} ch, "
            f"{dur:.6f} s, {video_path.stat().st_size:,} B, sha256 {video_sha}"
        )
    except Exception as exc:  # noqa: BLE001
        v_detail = f"ffprobe error: {exc}"
    audit.check("demo video h264 2560x1440 30 fps + AAC, 161.433 s, 4,843 frames and hash", v_ok, v_detail)

    audit.info("release archive", "10_Releases/skyscout_v0.1.0.zip and 08_AuditReceipts/SHA256SUMS.txt are produced by scripts/build_release.py after this log and verified by scripts/zip_audit.py")

    # ---------------------------------------------------------------- 09 summary
    audit.section("09", "Summary")
    audit.raw(f"  checks: {audit.ok + audit.fail} run, {audit.ok} OK, {audit.fail} FAIL, {audit.skip} SKIP")
    if audit.fail == 0:
        audit.raw("  result: STATIC OK (maker-side static/structural checks only; NOT formal PASS; independent verification pending Antigravity)")
    else:
        audit.raw("  result: STATIC FAIL - resolve the failing checks above")
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description="SkyScout maker-side static audit")
    parser.add_argument("--log", help="write the deterministic audit report to this path")
    args = parser.parse_args()
    audit = run_static_audit()
    text = "\n".join(audit.lines).rstrip("\n") + "\n"
    if args.log:
        log_path = Path(args.log)
        if not log_path.is_absolute():
            log_path = (Path.cwd() / log_path).resolve()
        log_path.write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0 if audit.fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
