# SkyScout - `02_SourceCode`

## 1. Identity

| Field | Value |
| :--- | :--- |
| Module | `skyscout` (PHANToM SkyScout) |
| Version / schema | `0.1.0` / `1.0.0` |
| Event | Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 |
| Category | VAL/GC - Utility Placement & Ability Analysis Engine + Operator Tendency & Sniper Profiler |
| Entrant | Jack Hu (solo, PHANToM Grid) |
| Delivered data scope | `gc_na_2026` - 82 series, 196 games, 4,017 rounds |
| Cost / network | `$0.00`, offline; no paid API calls |
| Landing status | Built in the mirror sandbox. Formal testing, GitHub PUBLIC publication and Devpost submission are pending Antigravity. |

## 2. What This Module Is - And Is Not

**Is:** an offline Python 3.12 extraction/aggregation pipeline plus a framework-free static web dashboard. It turns a local GRID starter clone into four coach-facing views:

- **Utility Atlas** - per map/side/team/ability, the 12x12 cell where utility was cast, the caster's 8-way facing sector, and outcome rates in fixed windows.
- **Operator Profiler** - buy-phase Operator usage, kills, deaths, side/map splits and killer-to-victim distance bins for each player.
- **Comp Ledger** - five-agent composition records against the team's map/side round baseline.
- **Scouting Brief** - deterministic counter notes built from the selected team/map, exportable as Markdown.
- **Method & Evidence** - definitions, thresholds, QA status and licence notes in the same static app.

**Is not:**

- Not a landing-spot predictor. The cell is the caster's position at the cast frame; the arrow is facing direction.
- Not a causal model. Conversion, punish and win-share are unadjusted associations inside 6 s / 6 s / 3 s windows.
- Not a redistribution of GRID data. No event rows, frames, per-event coordinates, player positions or archives are written to `web/` or committed.
- Not an official Riot Games, Cloud9, JetBrains or GRID product, and not a betting or player-valuation tool.

## 3. I-O Contract

### Inputs (local only, never committed)

| Input | Default path | Read for |
| :--- | :--- | :--- |
| Local GRID starter clone | `C:\Users\user\stl-grid-data` (override with `--data-dir` or `STL_DATA_DIR`) | `val/events_*_grid.jsonl.zst`, `val-ability-supplements/*.jsonl.zst`, series index |
| Scope | `--scope gc_na_2026` (choices: `gc_na_2026`, `gc_na_split2_2026`, `cloud9`, `all`) | series selection |

### Outputs

| Output | Path | Notes |
| :--- | :--- | :--- |
| Web bundle | `web/data/aggregate.json` | 4,861,670 bytes, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6` for the delivered run |
| `file://` wrapper | `web/data/aggregate.js` | `window.SKYSCOUT_DATA = <same payload>;` |
| Run receipt | `../08_AuditReceipts/pipeline_run.json` | command, scope, counts, QA, output hash, runtime, per-series audit |
| Series audit | `../08_AuditReceipts/series_audit.json` | 82 rows, one per series |

Bundle keys (schema `1.0.0`): `meta`, `teams`, `utility`, `ability`, `operator_players`, `operator_cells`, `comps`, `team_rounds`, `players`. Full column definitions, math and QA gate meanings are in [`../01_Specs/ARCHITECTURE_SPEC.md`](../01_Specs/ARCHITECTURE_SPEC.md).

Hard invariants:

- `rounds` is a distinct-round count inside one bucket; it must not be summed across cells, sectors or abilities.
- Additive columns are `casts`, `conv`, `dmg`, `deaths`, `wins`.
- `utility` row = `[map, side, ability, team, cell, sector, casts, rounds, conv, dmg, deaths, wins]`.
- `ability` row = `[map, side, ability, team, casts, rounds, conv, dmg, deaths, wins]`.
- `team_rounds` row = `[team, map, side, rounds, wins]`; `comps` row = `[team, map, side, "a|b|c|d|e", rounds, wins]`.
- `operator_cells` row = `[pid, team, map, cell, "kill"|"death", count]`.
- Sample gates in the UI: `min_setup_n = 5` casts, `min_operator_rounds = 5` Operator rounds.

## 4. How to Run

Requirements: Python 3.12 with `orjson==3.12.0` and `zstandard==0.25.0` (`requirements.txt`). Media builders additionally use Pillow and matplotlib (`requirements-media.txt`). The dashboard itself needs only a browser.

```powershell
cd 02_SourceCode
python -m pip install -r requirements.txt

# Rebuild the delivered gc_na_2026 bundle and receipts from the local clone
.\run.ps1
# or explicitly:
python -X utf8 -m skyscout --data-dir C:\Users\user\stl-grid-data --scope gc_na_2026 `
  --out web/data --audit-out ..\08_AuditReceipts

# Open the dashboard
.\serve.ps1                    # http://127.0.0.1:8765
# or open web\index.html directly (loads web\data\aggregate.js)
```

Quick smoke run on two series (overwrites `web/data`, so back up the formal bundle first):

```powershell
python -X utf8 -m skyscout --scope gc_na_2026 --limit 2 --out ..\..\_smoke_out --audit-out ..\..\_smoke_out
```

Tests and media:

```powershell
python -X utf8 -m unittest discover -s tests -v      # 13 tests; formal execution belongs to Antigravity
python -X utf8 scripts\build_cover.py                # 03_CoverImage_16x9/cover_16x9.png
python -X utf8 scripts\build_slides.py               # 04_Slides_PDF/slides.pdf + temp frames
python -X utf8 scripts\build_video.py                # 05_DemoVideo_1440P/skyscout_demo_1440p.mp4
```

Dashboard URL parameters: `tab=atlas|operator|comps|brief|method`, `team`, `map`, `side`, `ability`, `klass`, `metric=volume|conv|punish|dmg|win`, `opteam`, `opplayer`, `opmap`, `compteam`, `compmap`, `briefteam`, `briefmap`.

## 5. Known Limitations

- Cast positions are 5 Hz interpolations; a fast peek can move roughly one cell at this grid resolution. `quality != "ok"` rows are dropped, not imputed.
- The 12x12 grid is uniform and ignores map geometry, walls and Riot callout names; cell and column labels are internal indices.
- Facing sector is not a projectile landing vector; flashes, mollies and smokes can curve or bounce and those effects are not modelled.
- Outcome windows (kill 6 s, caster death 6 s, ability damage 3 s) are short-horizon, unadjusted associations.
- The Operator ledger depends on buy-phase snapshots at `round-ended-freezetime`; dropped Operators and mid-round pickups are not attributed.
- Game Changers NA 2026 is one sample and is not representative of VCT Championship franchises. Series with 1 Hz feeds are excluded from the atlas.
- JetBrains IDE / Junie / AI-credit activation is pending account login and promo-code redemption; see `../07_SubmissionPackage/TOOLING_EXPLANATION.md`.

## 6. Landing List (for Antigravity)

- [ ] Re-run `python -X utf8 -m skyscout --scope gc_na_2026 --out web/data --audit-out ../08_AuditReceipts` independently and compare `pipeline_run.json` output SHA-256 with `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`.
- [ ] Run `python -X utf8 -m unittest discover -s tests -v` (13 tests) and record formal results.
- [ ] Re-run `scripts/static_audit.py` and re-check links, 0% CJK, raw-data exclusions and file sizes.
- [ ] Validate `04_Slides_PDF/slides.pdf` (9 pages) and `05_DemoVideo_1440P/skyscout_demo_1440p.mp4` (2560x1440, 30 fps, <= 180 s, H.264/AAC).
- [ ] Confirm no `.zst`, `.jsonl`, raw coordinates, JetBrains codes or files over 100 MB exist in the repo or release zip.
- [ ] Activate JetBrains tooling under the commander's account, redeem codes outside the repo and capture real usage evidence.
- [ ] Create the public GitHub repository, upload the demo video to YouTube, complete the Devpost submission, then move the event folder to G: after official confirmation.

## 7. Static Check Record

Recorded in [`../08_AuditReceipts/static_checks.log`](../08_AuditReceipts/static_checks.log) by [`scripts/static_audit.py`](scripts/static_audit.py) (maker-side static and structural checks only; the unit test suite is not executed there and no formal PASS is claimed). Latest run: 36 checks run, 36 OK, 0 FAIL, 0 SKIP.

- `py_compile` on 14 Python files (6 `skyscout` modules, `tests/test_core.py`, 7 `scripts/*.py`): OK; `node --check web/app.js`: OK.
- JSON parse and consistency: `web/data/aggregate.json` (4,861,670 B, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`), `aggregate.js` wrapper equals the JSON payload, `../08_AuditReceipts/{pipeline_run,series_audit,summary_stats}.json`, and `scripts/narration.json`; bundle schema keys, row counts, grid/windows/thresholds and 7/7 QA gates verified.
- `tests/test_core.py`: 13 test methods inventoried by AST only (not executed by the static audit).
- README checks: 17 required sections; 4 Mermaid blocks match `01_Specs/*.mmd` after newline/whitespace normalization; 12-row Table 1 matches `table1_resource_defense_matrix.csv`; 10 drawer links and the cover image link are present.
- English deliverables CJK scan: 0 CJK characters. Local Markdown link scan: 0 broken links.
- Repository scans at audit time: 0 raw-data extensions, 0 Python cache artifacts, 0 archives outside `10_Releases`, 0 local dataset mirrors, 0 files >= 100 MB (largest: 27,566,591 B demo video), 0 promo-code matches in file contents (2 tokens read from the external temp note), 0 secret-like file names; root and `02_SourceCode` `.gitignore` rules verified.
- Media: cover PNG 1920x1080 (239,050 B); 5 screenshots 1500x940; PDF 9 pages 768x432 pt (1,202,060 B); video H.264 2560x1440 30 fps + AAC stereo 44.1 kHz, 4,843 frames, 161.433333 s (27,566,591 B).
- Release archive: `../10_Releases/skyscout_v0.1.0.zip` is produced by [`scripts/build_release.py`](scripts/build_release.py) after this log and verified by [`scripts/zip_audit.py`](scripts/zip_audit.py); entry count, size and SHA-256 are recorded in [`../10_Releases/RELEASE_NOTES.md`](../10_Releases/RELEASE_NOTES.md).

Development note: the 13-test suite is delivered for Antigravity to execute; any earlier development smoke run is not a formal gate or acceptance. OpenCode does not claim formal PASS.
