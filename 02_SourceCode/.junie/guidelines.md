# SkyScout - JetBrains Junie Project Guidelines

These guidelines describe how an IDE agent such as JetBrains Junie should work
inside `02_SourceCode/` when helping with SkyScout.

## Project facts

- Project: PHANToM SkyScout 0.1.0, schema 1.0.0.
- Event: Cloud9 x JetBrains: Sky's The Limit Hackathon 2026, Category 1 (VAL/GC).
- Pipeline: pure Python 3.12, offline, reads a local GRID starter clone.
- Dashboard: vanilla HTML/CSS/JS in `web/`, no framework, no build step.
- Data scope for the delivered bundle: `gc_na_2026` (82 series, 196 games, 4,017 rounds).

## Commands

- Full pipeline: `python -X utf8 -m skyscout --scope gc_na_2026 --out web/data --audit-out ../08_AuditReceipts`
- Unit tests: `python -X utf8 -m unittest discover -s tests -v`
- Local server: `.\serve.ps1` (http://127.0.0.1:8765)
- Syntax checks: `python -m py_compile skyscout\*.py tests\test_core.py` and `node --check web\app.js`

Run commands from `02_SourceCode/`. Never run builds on the G: cloud-synced drive.

## Data and security rules

- Never commit raw GRID data, `.zst`, `.jsonl`, `.parquet`, `.sqlite`, `.duckdb` or local clones.
- Never read `C:\Users\user\stl-grid-data` from web code or copy it into `web/`.
- Never commit JetBrains promo codes, API keys or `.env` files.
- Only aggregate counts, cells, sectors and rates may leave the pipeline.
- Rates below 5 casts (`MIN_SETUP_N`) or profiles below 5 Operator rounds must stay masked or tagged.
- `rounds` is a distinct-round count per bucket and must never be summed across cells, sectors or abilities.

## Code style

- Keep the pipeline deterministic and standard-library-first (orjson + zstandard only).
- Fail closed on QA mismatches; do not silently coerce unknown ability ids.
- Preserve the compact array schema in `web/data/aggregate.json`; column order is documented in `01_Specs/ARCHITECTURE_SPEC.md`.
- The dashboard must keep working from `file://` through `web/data/aggregate.js`.
- Keep public docs and UI copy in English, with no CJK characters.
- Do not claim formal test acceptance; independent verification belongs to Antigravity.
