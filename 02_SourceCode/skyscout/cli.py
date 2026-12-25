"""Command line entry point for the SkyScout extraction pipeline.

Usage (from ``02_SourceCode``)::

    python -m skyscout --scope gc_na_2026 --out web/data --audit-out ../08_AuditReceipts

The pipeline reads the local GRID starter clone (``--data-dir`` or
``STL_DATA_DIR``), extracts aggregate fragments series by series, merges them
and writes a compact aggregate bundle plus an audit receipt.  Raw events are
never written anywhere.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import orjson
import zstandard as zstd

from . import config as C
from .aggregate import merge_fragments, sha256_bytes
from .extract import extract_series, load_series_rows

SCOPES: dict[str, tuple[str, Callable[[dict[str, str]], bool]]] = {
    "gc_na_2026": (
        "Game Changers NA 2026 (Kickoff + Split 1 + Split 2)",
        lambda r: r.get("event", "").startswith("Game Changers NA") and "2026" in r.get("event", ""),
    ),
    "gc_na_split2_2026": (
        "Game Changers NA - Split 2 2026",
        lambda r: r.get("event", "") == "Game Changers NA - Split 2 2026",
    ),
    "cloud9": (
        "Cloud9 series across all events (includes 1 Hz VCT Americas 2025 for Operator profile)",
        lambda r: "Cloud9" in r.get("teams", ""),
    ),
    "all": ("All VAL series in the local GRID starter clone", lambda r: True),
}


def _select_series(data_dir: Path, scope_key: str, limit: int | None) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    rows = load_series_rows(data_dir)
    _, matcher = SCOPES[scope_key]
    selected: list[dict[str, str]] = []
    excluded: list[dict[str, str]] = []
    for row in rows:
        if not matcher(row):
            continue
        sid = row["series_id"]
        feed = data_dir / "val" / f"events_{sid}_grid.jsonl.zst"
        if not feed.exists():
            excluded.append({"series_id": sid, "event": row.get("event", ""), "reason": "missing_feed"})
            continue
        selected.append(row)
    selected.sort(key=lambda r: (r.get("scheduled_start", ""), r["series_id"]))
    if limit is not None and limit > 0:
        selected = selected[:limit]
    return selected, excluded


def run_pipeline(
    data_dir: Path,
    scope_key: str,
    out_dir: Path,
    audit_dir: Path,
    *,
    limit: int | None = None,
    quiet: bool = False,
    argv: list[str] | None = None,
) -> dict[str, Any]:
    if scope_key not in SCOPES:
        raise SystemExit(f"unknown scope {scope_key!r}; choose from {sorted(SCOPES)}")
    scope_label, _ = SCOPES[scope_key]
    selected, excluded = _select_series(data_dir, scope_key, limit)
    if not selected:
        raise SystemExit("no series matched the requested scope")

    out_dir.mkdir(parents=True, exist_ok=True)
    audit_dir.mkdir(parents=True, exist_ok=True)

    t_start = time.time()
    fragments: list[dict[str, Any]] = []
    per_series: list[dict[str, Any]] = []
    for i, row in enumerate(selected, 1):
        t0 = time.time()
        sid = row["series_id"]
        try:
            frag = extract_series(data_dir, row)
        except Exception as exc:  # noqa: BLE001 - record and keep batch moving
            print(f"[{i:03d}/{len(selected)}] FAIL {sid} {row.get('event','')}: {exc}", flush=True)
            excluded.append({"series_id": sid, "event": row.get("event", ""), "reason": f"extract_error: {exc}"})
            continue
        dt = time.time() - t0
        fragments.append(frag)
        s = frag["series"]
        per_series.append({
            "series_id": sid, "event": s["event"], "teams": s.get("teams", ""),
            "maps": s.get("maps", []), "games": s["games"], "rounds": s["rounds"],
            "rounds_resolved": s["rounds_resolved"], "low_rate": s["low_rate"],
            "atlas_included": s["atlas_included"],
            "supplement_rows": s["supplement"].get("rows", 0),
            "supplement_ok": s["supplement"].get("ok", 0),
            "atlas_rows": len(frag["atlas"]), "ability_rows": len(frag["ability"]),
            "operator_players": len(frag["op_rows"]),
            "dropped_abandoned_rounds": s["counters"].get("dropped_abandoned_rounds", 0),
            "seconds": round(dt, 2),
        })
        if not quiet:
            print(
                f"[{i:03d}/{len(selected)}] {sid} {s['event']} | {s.get('teams','')[:44]:44s} | "
                f"maps={len(s['maps'])} rounds={s['rounds']} atlas={'Y' if s['atlas_included'] else 'N'} "
                f"casts={s['supplement'].get('ok',0)} {dt:.1f}s",
                flush=True,
            )

    if not fragments:
        raise SystemExit("all selected series failed extraction")

    bundle = merge_fragments(
        fragments,
        scope={
            "id": scope_key,
            "label": scope_label,
            "events": sorted({r.get("event", "") for r in selected}),
            "requested_series": len(selected),
            "processed_series": len(fragments),
            "limit": limit,
        },
        excluded_series=excluded,
    )
    audit_series = bundle.pop("_audit_series", [])
    bundle.pop("_excluded_series", None)

    payload = orjson.dumps(bundle, option=orjson.OPT_SERIALIZE_NUMPY)
    bundle_path = out_dir / "aggregate.json"
    bundle_path.write_bytes(payload)
    # Script wrapper so the dashboard also works when opened directly from file://
    js_payload = b"window.SKYSCOUT_DATA = " + payload + b";\n"
    (out_dir / "aggregate.js").write_bytes(js_payload)

    # audit receipts (kept out of the web bundle)
    (audit_dir / "series_audit.json").write_bytes(orjson.dumps(per_series, option=orjson.OPT_INDENT_2))
    run_receipt = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "command": "python -m skyscout " + " ".join(argv if argv is not None else sys.argv[1:]),
        "scope": bundle["meta"]["scope"],
        "counts": bundle["meta"]["counts"],
        "qa": bundle["meta"]["qa"],
        "qa_all_ok": bundle["meta"]["qa_all_ok"],
        "output": {
            "file": "aggregate.json",
            "bytes": len(payload),
            "sha256": sha256_bytes(payload),
        },
        "runtime_seconds": round(time.time() - t_start, 2),
        "series_seconds_sum": round(sum(p["seconds"] for p in per_series), 2),
        "environment": {
            "python": platform.python_version(),
            "orjson": orjson.__version__,
            "zstandard": zstd.__version__,
        },
        "series": audit_series,
        "excluded": excluded,
    }
    (audit_dir / "pipeline_run.json").write_bytes(orjson.dumps(run_receipt, option=orjson.OPT_INDENT_2))

    if not quiet:
        print(
            f"DONE series={len(fragments)} rounds={bundle['meta']['counts']['rounds']} "
            f"atlas_casts={bundle['meta']['counts']['atlas_casts']} qa_all_ok={bundle['meta']['qa_all_ok']} "
            f"bytes={len(payload)} sha256={run_receipt['output']['sha256'][:16]} "
            f"total={run_receipt['runtime_seconds']}s",
            flush=True,
        )
    return run_receipt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m skyscout", description="PHANToM SkyScout aggregate pipeline")
    parser.add_argument("--data-dir", default=C.DEFAULT_DATA_DIR, help="path to local GRID starter clone")
    parser.add_argument("--scope", default="gc_na_2026", choices=sorted(SCOPES), help="series selection scope")
    parser.add_argument("--out", default="web/data", help="directory for aggregate.json (web bundle)")
    parser.add_argument("--audit-out", default="../08_AuditReceipts", help="directory for pipeline receipts")
    parser.add_argument("--limit", type=int, default=None, help="optional cap on series count (smoke runs)")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)
    receipt = run_pipeline(
        Path(args.data_dir), args.scope, Path(args.out), Path(args.audit_out),
        limit=args.limit, quiet=args.quiet, argv=argv if argv is not None else sys.argv[1:],
    )
    return 0 if receipt["counts"]["series"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
