# SkyScout - Utility Placement & Operator Scouting Cockpit

> **Category 1 (VAL/GC) entry for Cloud9 x JetBrains: Sky's The Limit Hackathon 2026** - an offline Python pipeline plus a framework-free static web cockpit that turns GRID VALORANT event feeds into cast-origin utility maps, Operator profiles, composition ledgers and a copy-ready scouting brief.
>
> **Entrant:** Jack Hu (solo, PHANToM Grid) | **Runtime cost:** `$0.00` | **License:** MIT (code) with GRID hackathon-only data terms | **Deadline:** 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei
>
> **Delivery status:** built and statically self-checked in the mirror sandbox. **Completed by Antigravity on 2026-12-25: 13/13 unit tests, 36/36 static checks, 10/10 archive checks; GitHub PUBLIC (https://github.com/jackhu24-ship-it/phantom-grid-skyscout) and YouTube (https://youtu.be/rwZr7ELeLiQ) are done; Devpost submission and JetBrains tooling evidence remain open. JetBrains tooling usage is **partially** complete (PyCharm 2026.3.2 installed, JetBrains account login and promo-code redemption done; opening the project in PyCharm and Junie usage still pending) (see [Tooling Explanation](07_SubmissionPackage/TOOLING_EXPLANATION.md)).

> **Revision note (2026-12-25, v0.1.0)**: first complete package - ten drawers populated, 4,861,670 B aggregate bundle (`gc_na_2026`), 9-page PDF slide deck, 161.433 s narrated 2560x1440 demo video (YouTube: https://youtu.be/rwZr7ELeLiQ), five headless-Chrome app screenshots, submission copy, audit receipts, public GitHub repo (https://github.com/jackhu24-ship-it/phantom-grid-skyscout), and release archive `skyscout_v0.1.0.zip` (see [release notes](10_Releases/RELEASE_NOTES.md)). JetBrains tooling evidence and Devpost submission remain open before the deadline.

![SkyScout cover - cast-origin utility atlas and operator cockpit](03_CoverImage_16x9/cover_16x9.png)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Key Results](#key-results)
- [What SkyScout Is And Is Not](#what-skyscout-is-and-is-not)
- [Architecture](#architecture)
- [How the Pipeline Works](#how-the-pipeline-works)
- [Four Diagrams + One Table](#four-diagrams--one-table)
- [Quick Start](#quick-start)
- [Repository Structure (10-Drawer Standard)](#repository-structure-10-drawer-standard)
- [Verification & Evidence](#verification--evidence)
- [Security & Compliance](#security--compliance)
- [Known Limitations](#known-limitations)
- [Landing List (for Antigravity)](#landing-list-for-antigravity)
- [Static Check Record](#static-check-record)
- [Submission & Links](#submission--links)
- [Roadmap](#roadmap)
- [Credits](#credits)

---

## Overview

**SkyScout** answers the questions a VALORANT coach actually asks from event data:

1. **Where** does a team start its utility, facing which way - and what tends to happen next?
2. **Who buys the Operator**, on which side and map, and from how far do those kills land?
3. **Which five-agent compositions** does a team win with, compared with its round baseline?
4. **What should an opponent prepare for**, exportable as a one-click Markdown scouting brief?
5. **Can a judge or coach audit the number** without leaving the dashboard?

The delivered bundle is built from the local GRID Cloud9 x JetBrains starter dataset under scope **`gc_na_2026`** (Game Changers NA 2026: Kickoff 14 series + Split 1 59 + Split 2 9 = **82 series**). The full run processed **196 games** and **4,017 rounds**, resolved **4,017 winners**, dropped **16 abandoned/restarted rounds**, read **135,844 supplement rows** and qualified **126,344 casts** across **12 maps**, **26 teams** and **109 mapped abilities** (0 unknown). The Operator ledger covers **80 players**, **1,527 Operator rounds**, **1,062 kills** and **885 deaths**. Runtime was **324.77 s** in a single offline Python 3.12 process.

The published bundle (`02_SourceCode/web/data/aggregate.json`, **4,861,670 bytes**, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`) contains aggregate counts, cells, sectors and rates only. No raw GRID rows, event frames, per-event coordinates, archives or promo codes are published.

---

## Key Features

- **Utility Atlas** - 12x12 cast-origin heatmap per team, map, side, ability class or ability, with an 8-way dominant facing sector per cell and five metrics: cast volume, kill conversion (6 s), caster punished (6 s), ability damage (3 s) and cast-level win share. Cells with fewer than 5 casts are hatched and their rates masked.
- **Operator Profiler** - buy-phase Operator usage by team, player, side and map: Operator rounds, kills, deaths, K/D, kills per Operator round and a 10-bin killer-to-victim distance histogram (0-100 m). Profile cards require at least 5 Operator rounds.
- **Comp Ledger** - team map/side round baseline beside observed five-agent compositions, with explicit sample sizes and `low n` tags below 8 rounds.
- **Scouting Brief** - deterministic counter notes assembled from the gated aggregate rows, with a one-click **Copy Markdown** export. No language model is called at runtime.
- **Method & Evidence** - metric definitions, grid and sector math, QA gate table, event/map coverage and licence notes inside the same static app.
- **Offline and framework-free** - the dashboard is hand-written HTML/CSS/JS. Double-click `02_SourceCode/web/index.html` (loads `data/aggregate.js`) or run `serve.ps1`; no build step, server, CDN or network request is required.
- **Fail-closed aggregation** - seven build-time structural QA gates must pass before the bundle is written. Unknown ability ids fail the run rather than being silently dropped.
- **Complete handoff package** - ten populated drawers including four Mermaid diagrams, a resource-defense matrix, a 1920x1080 cover, a 9-page PDF deck, a 161.433 s 1440p narrated demo video, five live-app screenshots, submission copy and a release archive.

---

## Key Results

| Item | Value |
| :--- | :--- |
| Scope | `gc_na_2026`: 82 series, 196 games, 4,017 rounds, all 5 Hz |
| Qualified casts | 126,344 of 135,844 supplement rows read |
| Distinct teams / maps / abilities | 26 / 12 / 109 (0 unknown ability ids) |
| Operator ledger | 80 players, 1,527 Operator rounds, 1,062 kills, 885 deaths |
| Abandoned or restarted rounds dropped | 16 (`rounds_resolved == rounds == 4,017`) |
| Build-time QA gates | 7 / 7 true (`qa_all_ok = true`) |
| Full-run runtime | 324.77 s, single process, offline, `$0.00` |
| Aggregate bundle | 4,861,670 B, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6` |
| Demo video | 2560x1440, 30 fps, 161.433 s, H.264/AAC, 27,566,591 B, SHA-256 `6511f89f1e8d6fe0d081b7f9480816dd5db7097890277ed8fe2a3853e97ee65a` |
| Slide deck | 9 pages, 16:9, 1,202,060 B, SHA-256 `55b5b02c415b1fc6f1069a4824fa46604ed23b36aabd3f5a350a97911dc7c875` |
| Cover image | 1920x1080 PNG, 239,050 B, SHA-256 `ec071e1b6a6c678b14413e8b576194b9f85ecdf0b41152fb6a458092c349182d` |
| Unit tests delivered | 13 tests in `02_SourceCode/tests/test_core.py` (13/13 PASS) |

**Examples from the delivered bundle**

- **Cloud9 GC on Lotus, Attack:** team round record 53-23 (69.7%) across 76 rounds; Defense 33-38 (46.5%) across 71 rounds. Attack atlas: 1,228 qualified casts across 900 ability-rounds; top volume abilities Dark Cover 180, Prowler 131, High Gear 119, Haunt 91, Razorvine 91, Shear 85.
- **Dark Cover (Cloud9 GC, Lotus, Attack):** 36 kill conversions (20%), 7 casts punished (4%), 134/180 cast-level win share (74%).
- **Operator Profiler, marceline (Cloud9 GC):** 59 Operator rounds in 402 rounds played (14.7%), 55 kills, 35 deaths, K/D 1.57, 0.93 kills per Operator round. Kill-distance histogram across 10 m bins: `6, 16, 13, 16, 3, 0, 1, 0, 0, 0`; 20 of 55 kills (36%) at 30 m or farther.

> `rounds` is a distinct-round count inside one bucket. It must never be summed across cells, sectors or abilities. Only `casts`, `conv`, `dmg`, `deaths` and `wins` are additive. These are descriptive associations, not causal estimates.

---

## What SkyScout Is And Is Not

**Is:** an offline Python 3.12 extraction/aggregation pipeline (`skyscout`) plus a static five-tab cockpit that presents the same aggregate bundle as a scouting workflow and exports a Markdown brief.

**Is not:**

- **Not a landing-spot predictor.** The cell is the caster's position at the cast frame and the arrow is the caster's facing direction. The feed does not contain a projectile endpoint and SkyScout does not invent one.
- **Not a causal model.** Kill conversion, caster punishment and ability damage are unadjusted short-window associations.
- **Not a redistribution of GRID data.** No raw event rows, frames, per-event coordinates, player positions or archives are written to `web/`, the repository or the release archive.
- **Not an official Riot Games, Cloud9, JetBrains or GRID product**, and not a betting or player-valuation tool.

---

## Architecture

```
Local GRID starter clone (never committed, read-only input boundary)
        |
        v
skyscout.extract  -- per series: scan event feed once, resolve active game,
        |            register rounds via game-started-round, drop abandoned
        |            rounds, resolve winners, read Operator snapshots,
        |            peek/join 5 Hz ability supplement -> cell + sector
        v
skyscout.aggregate -- merge series fragments, build rollups, run 7 QA gates
        |
        +--> web/data/aggregate.json  (aggregate counts and rates only)
        +--> web/data/aggregate.js    (file:// wrapper of the same payload)
        +--> 08_AuditReceipts/pipeline_run.json + series_audit.json
        |
        v
Static dashboard (HTML/CSS/JS, no framework, no network)
  Utility Atlas | Operator Profiler | Comp Ledger | Scouting Brief | Method & Evidence
```

Full definitions, schema and QA semantics: [01_Specs/ARCHITECTURE_SPEC.md](01_Specs/ARCHITECTURE_SPEC.md).

### I-O Contract

**Inputs (local only, never committed)**

| Input | Default path | Used for |
| :--- | :--- | :--- |
| Local GRID starter clone | `C:\Users\user\stl-grid-data` (override with `--data-dir` or `STL_DATA_DIR`) | `val/events_*_grid.jsonl.zst`, `val-ability-supplements/*.jsonl.zst`, series index, map bounds |
| Scope | `--scope gc_na_2026` (choices: `gc_na_2026`, `gc_na_split2_2026`, `cloud9`, `all`) | Series selection |

**Outputs**

| Output | Path | Notes |
| :--- | :--- | :--- |
| Web bundle | `02_SourceCode/web/data/aggregate.json` | 4,861,670 B, SHA-256 `ac443fd...9d1ad6` for the delivered run |
| `file://` wrapper | `02_SourceCode/web/data/aggregate.js` | `window.SKYSCOUT_DATA = <same payload>;` |
| Run receipt | `08_AuditReceipts/pipeline_run.json` | command, counts, QA, output hash, runtime, per-series rows |
| Series audit | `08_AuditReceipts/series_audit.json` | 82 rows, one per series |

**Bundle schema (`1.0.0`):** keys `meta`, `teams`, `utility`, `ability`, `operator_players`, `operator_cells`, `comps`, `team_rounds`, `players`.

- `utility` row: `[map, side, ability, team, cell, sector, casts, rounds, conv, dmg, deaths, wins]` - 78,052 rows.
- `ability` row: `[map, side, ability, team, casts, rounds, conv, dmg, deaths, wins]` - 6,556 rows.
- `team_rounds` row: `[team, map, side, rounds, wins]` - 304 rows.
- `comps` row: `[team, map, side, "a|b|c|d|e", rounds, wins]` - 476 rows.
- `operator_cells` row: `[pid, team, map, cell, "kill"|"death", count]` - 1,737 rows.
- Object rows: `operator_players` (80), `players` (125), `teams` (26), plus `meta` metadata and QA status.

**Hard invariants:** `rounds` is a distinct-round count per bucket and is non-additive across cells/sectors/abilities; additive columns are `casts`, `conv`, `dmg`, `deaths`, `wins`; sample gates are `min_setup_n = 5` casts and `min_operator_rounds = 5` Operator rounds.

---

## How the Pipeline Works

1. **Select series** in the requested scope (`gc_na_2026`: 82 series across Kickoff, Split 1 and Split 2).
2. **Resolve the active game** from the final series-state snapshot as the last game that is not finished; ignore rounds from games absent from that state (16 abandoned/restarted rounds dropped).
3. **Register rounds** only through the `game-started-round` transition (ignore duplicate `round-started-freezetime`) and resolve winners from `team-won-round`.
4. **Read Operator snapshots** at `round-ended-freezetime`; count kills where the killer's `weaponKills` delta is `operator` and deaths where the victim held the Operator at the round snapshot.
5. **Classify the supplement feed**: declared low-rate list or frame-gap probe above 600 ms means 1 Hz - operator ledger only, excluded from the atlas. All 82 delivered series are 5 Hz.
6. **Qualify casts**: keep rows with `in_grid == true`, `quality == "ok"` and a mapped ability id. Map the cast position to a row-major 12x12 cell (`cell = row * 12 + col`) and the view vector to eight 45-degree sectors counter-clockwise from East (`atan2(vy, vx)`).
7. **Aggregate and gate**: merge series fragments, compute additive rollups, run seven fail-closed QA gates, write `aggregate.json` / `aggregate.js` and receipts. The dashboard reads the same bundle offline.

---

## Four Diagrams + One Table

**Figure 1 - System topology**

```mermaid
flowchart TD
    subgraph RAW["Local GRID data (never committed)"]
        EV["val/events_*_grid.jsonl.zst<br/>event feed + observations"]
        SUP["val-ability-supplements/*.jsonl.zst<br/>5 Hz cast / position / view"]
        MET["meta/ series index"]
    end
    subgraph PIPE["skyscout pipeline (Python 3.12, offline)"]
        EX["extract.py<br/>active game, rounds, winners,<br/>operator snapshots, cast cells"]
        AG["aggregate.py<br/>merge fragments, rollups, QA gates"]
        CLI["cli.py<br/>--scope gc_na_2026 / cloud9 / all"]
    end
    subgraph OUT["Aggregate-only outputs"]
        BUN["web/data/aggregate.json<br/>+ aggregate.js wrapper"]
        AUD["08_AuditReceipts/<br/>pipeline_run.json + series_audit.json"]
    end
    subgraph WEB["Static dashboard (no framework, offline)"]
        U["Utility Atlas<br/>12x12 cast-origin heat + aim sectors"]
        OP["Operator Profiler<br/>OP rounds, K/D, distance histogram"]
        CO["Comp Ledger<br/>comps and round baselines"]
        BR["Scouting Brief<br/>counter drills, Markdown export"]
    end
    MET --> CLI
    EV --> EX
    SUP --> EX
    EX --> CLI
    CLI --> AG
    AG --> BUN
    AG --> AUD
    BUN --> U
    BUN --> OP
    BUN --> CO
    BUN --> BR
    RAW -. "aggregate only; no positions or raw rows" .-> OUT
```

**Figure 2 - Request/response sequence**

```mermaid
sequenceDiagram
    autonumber
    participant CLI as cli.py
    participant EX as extract.py
    participant FS as GRID feed + supplement
    participant AG as aggregate.py
    participant OUT as aggregate.json / receipts
    CLI->>FS: list series in scope (gc_na_2026 = 82 series)
    loop each series (single process, sequential)
        CLI->>EX: extract_series(data_dir, series_row)
        EX->>FS: scan event feed once
        Note over EX: active game = last unfinished game;<br/>round registration only on game-started-round
        EX->>EX: drop rounds of abandoned/restarted games<br/>resolve winners from team-won-round
        EX->>EX: read operator snapshots at round-ended-freezetime
        EX->>FS: peek supplement (low-rate probe + rows)
        EX->>EX: keep quality=ok, in_grid rows;<br/>cell = row-major 12x12, sector = 8x45 aim bins
        EX-->>CLI: fragment (atlas, ability, comps, operator rows)
    end
    CLI->>AG: merge_fragments(fragments, scope)
    AG->>AG: roll up utility / ability / operator / comps
    AG->>AG: run 7 QA gates (qa_all_ok)
    AG-->>OUT: aggregate.json + aggregate.js + pipeline_run.json
    CLI->>OUT: series_audit.json (per-series rows)
```

**Figure 3 - State machine**

```mermaid
stateDiagram-v2
    [*] --> SeriesSelected
    SeriesSelected --> FeedParsed: event feed opened and scanned once
    FeedParsed --> ActiveGamesResolved: games present in final series state
    ActiveGamesResolved --> RoundsValidated: round-1..N registered only via game-started-round
    RoundsValidated --> AbandonedDropped: rounds of absent games removed
    AbandonedDropped --> RateClassified: declared low-rate event OR frame gap > 600 ms
    RateClassified --> OperatorLedger: 5 Hz or 1 Hz
    RateClassified --> AtlasJoin: 5 Hz only
    AtlasJoin --> CastsQualified: in_grid is true AND quality == ok
    CastsQualified --> CellSectorAssigned: row-major cell + 8-sector aim bin
    CellSectorAssigned --> FragmentEmitted
    OperatorLedger --> FragmentEmitted
    FragmentEmitted --> Merged: merge_fragments across series
    Merged --> QAGated: 7 structural checks
    QAGated --> BundleWritten: qa_all_ok == true
    QAGated --> [*]: qa_all_ok == false (fail closed)
    BundleWritten --> [*]
```

**Figure 4 - Trust boundary**

```mermaid
flowchart LR
    subgraph LIC["GRID dataset boundary (hackathon-only licence)"]
        G1["Raw event feeds<br/>val/events_*.jsonl.zst"]
        G2["Ability supplements<br/>val-ability-supplements/*.jsonl.zst"]
    end
    subgraph LOCAL["Local processing boundary (this machine only)"]
        P["skyscout extract + aggregate"]
        R["Private receipts<br/>series_audit.json, pipeline_run.json"]
    end
    subgraph PUB["Public artifact boundary (submission repo / zip)"]
        A["aggregate.json / aggregate.js<br/>counts, cells, sectors, rates only"]
        D["Dashboard HTML/CSS/JS"]
        S["Docs, slides, cover, demo video"]
    end
    G1 --> P
    G2 --> P
    P --> R
    P -->|"no raw rows, no per-event positions,<br/>no player coordinates"| A
    A --> D
    D --> S
    X["Raw GRID files, tokens,<br/>JetBrains codes"] -. "NEVER copied (git-ignored / outside repo)" .-> PUB
    Y["Low-rate 1 Hz series"] -. "excluded from atlas,<br/>operator ledger only" .-> A
    Z["Cells with n < 5 casts"] -. "rates masked in UI,<br/>hatched in atlas" .-> D
```

**Table 1 - Resource defense matrix**

| Resource / Risk | Defense Mechanism | Threshold | Verification | Status |
| :--- | :--- | :--- | :--- | :---: |
| Raw GRID redistribution | Aggregate-only bundle; raw globs git-ignored; no per-event positions in outputs | 0 raw rows in web/data and release zip | `scripts/zip_audit.py` + `.gitignore` inspection + bundle schema check | HOLDS (build-time) |
| Abandoned or restarted games | Rounds kept only for games present in final series state | 16 abandoned rounds dropped across 82 series | `08_AuditReceipts/series_audit.json`; `tests/test_core.py::test_feed_rounds_and_abandoned_game` | HOLDS (build-time) |
| Duplicate round registration | Only `game-started-round` counts; `round-started-freezetime` ignored | `rounds_resolved == rounds` (4,017) | `meta.counts.rounds` vs `series_audit` sum; `test_core` | HOLDS (build-time) |
| Low-rate (1 Hz) feeds | Declared list plus frame-gap probe > 600 ms; atlas excluded; operator ledger only | 0 low-rate series inside `gc_na_2026` | `meta.excluded_low_rate_events`; `test_core::SupplementRateTests` | HOLDS (build-time) |
| Unknown ability ids | Fail-closed QA gate listing unmapped id | 0 unknown of 109 abilities | `meta.qa.unknown_abilities == []` | HOLDS (build-time) |
| Small-sample overclaim | Rate masking below gate; hatched cells; `low n` tags | `MIN_SETUP_N=5` casts; `MIN_OPERATOR_ROUNDS=5` OP rounds | `meta.thresholds`; `web/app.js` masking; `test_core` | HOLDS (build-time) |
| Rollup arithmetic mismatch | Cell buckets summed to ability totals; non-additive rounds excluded from comparison | 0 mismatches | `meta.qa.utility_rollup_matches_ability` | HOLDS (build-time) |
| Memory and runtime | Single sequential process; per-series fragments; compact column arrays; orjson + zstd | Budget 4-8 min on 16 GB RAM | `pipeline_run.json` `runtime_seconds=324.77`; single-series peak RSS ~38 MB | MEASURED |
| Secrets and promo codes | JetBrains codes kept outside the repo in a temp note; `.gitignore` excludes secrets/env | 0 secret files in repo or zip | static scan of repo file list and zip entries | HOLDS (build-time) |
| External network and spend | Offline pipeline and offline-friendly dashboard; no paid API calls | `$0.00` spend; 0 outbound calls | imports and run log review | HOLDS (build-time) |
| GitHub >100 MB blob limit | Every artifact measured before commit | All files < 100 MB | >100MB scan across event tree and release zip; largest file is the 27,566,591 B demo video | MEASURED (zip audited) |
| Data licence and attribution | GRID licence note carried in `meta.license_note`; no endorsement claims; derived-data boundaries documented | Hackathon use only | `01_Specs/COMPETITION_NOTES.md`; README Security & Compliance | HOLDS (build-time) |

Source files: [01_system_topology.mmd](01_Specs/01_system_topology.mmd) - [02_sequence_flow.mmd](01_Specs/02_sequence_flow.mmd) - [03_state_machine.mmd](01_Specs/03_state_machine.mmd) - [04_security_boundary.mmd](01_Specs/04_security_boundary.mmd) - [table1_resource_defense_matrix.csv](01_Specs/table1_resource_defense_matrix.csv) - [ARCHITECTURE_SPEC.md](01_Specs/ARCHITECTURE_SPEC.md)

---

## Quick Start

**View the live app (offline):**

```powershell
# Option A: double-click or open in a browser
02_SourceCode\web\index.html

# Option B: local static server (http://127.0.0.1:8765/)
cd 02_SourceCode
.\serve.ps1
```

**Rebuild the delivered bundle from a local GRID clone:**

```powershell
cd 02_SourceCode
python -m pip install -r requirements.txt
.\run.ps1    # python -X utf8 -m skyscout --data-dir C:\Users\user\stl-grid-data --scope gc_na_2026 --out web\data --audit-out ..\08_AuditReceipts
```

**Media, tests and checks** (run from `02_SourceCode`):

```powershell
python -X utf8 -m unittest discover -s tests -v      # 13 tests; 13/13 PASS
python -X utf8 scripts\build_cover.py                # 03_CoverImage_16x9/cover_16x9.png
python -X utf8 scripts\build_slides.py               # 04_Slides_PDF/slides.pdf + temp 2560x1440 frames
python -X utf8 scripts\build_video.py                # 05_DemoVideo_1440P/skyscout_demo_1440p.mp4
python -X utf8 scripts\static_audit.py --log ..\08_AuditReceipts\static_checks.log
python -X utf8 scripts\build_release.py              # 08_AuditReceipts/SHA256SUMS.txt + 10_Releases\skyscout_v0.1.0.zip
python -X utf8 scripts\zip_audit.py ..\10_Releases\skyscout_v0.1.0.zip
```

Requirements: Python 3.12 (`orjson==3.12.0`, `zstandard==0.25.0`; media extras in `requirements-media.txt`), Node.js for the `app.js` syntax check, `ffmpeg`/`ffprobe` for video build and metadata, and a browser. The pipeline and dashboard make no network calls and use no paid APIs.

---

## Repository Structure (10-Drawer Standard)

| Drawer | Contents | Open |
| :--- | :--- | :--- |
| `01_Specs` | Architecture spec, competition notes, four Mermaid diagrams, resource-defense matrix (Table 1) | [01_Specs](01_Specs) |
| `02_SourceCode` | `skyscout` package (extract, aggregate, CLI), static web app, 13 unit tests, build/audit scripts, `.junie/guidelines.md` | [02_SourceCode](02_SourceCode) |
| `03_CoverImage_16x9` | 1920x1080 cover image (`cover_16x9.png`) | [03_CoverImage_16x9](03_CoverImage_16x9) |
| `04_Slides_PDF` | 9-page 16:9 slide deck (`slides.pdf`) and `SLIDES_NOTES.md` | [04_Slides_PDF](04_Slides_PDF) |
| `05_DemoVideo_1440P` | 2560x1440, 30 fps, 161.433 s narrated demo (`skyscout_demo_1440p.mp4`) and `DEMO_VIDEO_NOTES.md` | [05_DemoVideo_1440P](05_DemoVideo_1440P) |
| `06_LiveApp` | Offline app guide (`LIVE_APP.md`) and five 1500x940 headless-Chrome screenshots | [06_LiveApp](06_LiveApp) |
| `07_SubmissionPackage` | Methodology write-up, Tooling Explanation (partially complete), AI workflow story, Devpost fields, submission checklist | [07_SubmissionPackage](07_SubmissionPackage) |
| `08_AuditReceipts` | Pipeline run receipt, per-series audit, summary stats, static check log and SHA-256 sums | [08_AuditReceipts](08_AuditReceipts) |
| `09_ChaosReports` | Data integrity and robustness audit (`DATA_AND_ROBUSTNESS_AUDIT.md`) | [09_ChaosReports](09_ChaosReports) |
| `10_Releases` | Release archive (`skyscout_v0.1.0.zip`) and `RELEASE_NOTES.md` | [10_Releases](10_Releases) |

**Key clickable artifacts**

| Artifact | Link |
| :--- | :--- |
| Live dashboard entry | [02_SourceCode/web/index.html](02_SourceCode/web/index.html) |
| App guide and screenshots | [06_LiveApp/LIVE_APP.md](06_LiveApp/LIVE_APP.md) |
| Source documentation (Rule 292 seven elements) | [02_SourceCode/README.md](02_SourceCode/README.md) |
| Methodology write-up | [07_SubmissionPackage/METHODOLOGY_WRITEUP.md](07_SubmissionPackage/METHODOLOGY_WRITEUP.md) |
| Tooling Explanation (partially complete) | [07_SubmissionPackage/TOOLING_EXPLANATION.md](07_SubmissionPackage/TOOLING_EXPLANATION.md) |
| AI-Powered Workflow Story | [07_SubmissionPackage/AI_SHOWCASE.md](07_SubmissionPackage/AI_SHOWCASE.md) |
| Devpost paste-ready fields | [07_SubmissionPackage/DEVPOST_FIELDS.md](07_SubmissionPackage/DEVPOST_FIELDS.md) |
| Submission checklist | [07_SubmissionPackage/SUBMISSION_CHECKLIST.md](07_SubmissionPackage/SUBMISSION_CHECKLIST.md) |
| Robustness and data-boundary audit | [09_ChaosReports/DATA_AND_ROBUSTNESS_AUDIT.md](09_ChaosReports/DATA_AND_ROBUSTNESS_AUDIT.md) |
| Release notes and archive hashes | [10_Releases/RELEASE_NOTES.md](10_Releases/RELEASE_NOTES.md) |
| Static check log | [08_AuditReceipts/static_checks.log](08_AuditReceipts/static_checks.log) |
| SHA-256 sums (release payload) | [08_AuditReceipts/SHA256SUMS.txt](08_AuditReceipts/SHA256SUMS.txt) |
| Manifest | [match_manifest.yaml](match_manifest.yaml) |

---

## Verification & Evidence

| Check (maker-side unless marked pending) | Result |
| :--- | :--- |
| Full `gc_na_2026` run | 82/82 series, 196 games, 4,017 rounds, 126,344 casts, 324.77 s (`08_AuditReceipts/pipeline_run.json`) |
| Build-time QA gates | 7/7 true (`qa_all_ok = true`); internal structural checks, not independent acceptance |
| Bundle hash | `aggregate.json` 4,861,670 B, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`; `aggregate.js` payload matches byte-for-byte |
| Static audit | [08_AuditReceipts/static_checks.log](08_AuditReceipts/static_checks.log): all static checks OK, 0 failures; 0 CJK chars in English deliverables, 0 broken local Markdown links, 0 raw-data files, 0 files >= 100 MB, 0 promo-code matches |
| Python / JS syntax | `py_compile` on all `skyscout` modules, tests and scripts OK; `node --check web/app.js` OK |
| Unit tests | 13 tests present in `tests/test_core.py`; **13/13 PASS** (`python -X utf8 -m unittest discover -s tests -v`) |
| Slides | 9 pages, 768x432 pt (16:9), 1,202,060 B; see [SLIDES_NOTES.md](04_Slides_PDF/SLIDES_NOTES.md) |
| Demo video | `ffprobe`: h264 2560x1440 30/1 fps + AAC stereo 44.1 kHz, 161.433 s, 4,843 frames, 27,566,591 B; midpoint frames match all 9 source slides; see [DEMO_VIDEO_NOTES.md](05_DemoVideo_1440P/DEMO_VIDEO_NOTES.md) |
| Live app | 5 tabs, `file://` offline mode, 5 screenshots (1500x940); see [LIVE_APP.md](06_LiveApp/LIVE_APP.md) |
| Release archive | `10_Releases/skyscout_v0.1.0.zip`; entries, size and SHA-256 recorded in [10_Releases/RELEASE_NOTES.md](10_Releases/RELEASE_NOTES.md) and checked by `scripts/zip_audit.py` (`testzip=None`, entry hashes equal disk) |
| Drawer completeness | 10 / 10 drawers non-empty |
| Independent verification | **Completed 2026-12-25** (Antigravity): 13/13 unit tests, 36/36 static checks, 10/10 archive checks; publication (GitHub/YouTube) done; Devpost submission pending |

---

## Security & Compliance

- **Aggregate-only output boundary.** `web/data` and the release payload contain aggregate arrays and metadata only. No raw GRID rows, event frames, round kill logs, per-event positions or player coordinates are published. Cells are internal 12x12 grid indices, not Riot callouts.
- **Hackathon-only dataset licence.** GRID data is used solely inside this hackathon project and is never redistributed. `meta.license_note` and [LICENSE](LICENSE) carry the restriction. SkyScout is independent and not affiliated with or endorsed by Riot Games, Cloud9, JetBrains or GRID.
- **Offline, zero-cost.** The pipeline and dashboard make no outbound network calls and call no paid APIs (`$0.00`). No personal data is collected.
- **Secrets and promo codes.** JetBrains promo codes are stored in a temp note outside the repository and excluded by `.gitignore` (`cloud9_jetbrains_codes*`, `.env`, `*.key`, `*.pem`). Static scans check repo files and archive entries for code strings and secret-like filenames.
- **Sample-size and honesty gates.** Rates are masked below 5 casts, Operator cards require 5 Operator rounds, small compositions are tagged `low n`, and `rounds` is never presented as additively summable across buckets.
- **GitHub and upload red lines.** No file in the package approaches 100 MB (largest: 27,566,591 B demo video). The release archive is built only after static checks and excludes caches, raw data and secrets.
- Full review: [09_ChaosReports/DATA_AND_ROBUSTNESS_AUDIT.md](09_ChaosReports/DATA_AND_ROBUSTNESS_AUDIT.md) and [01_Specs/COMPETITION_NOTES.md](01_Specs/COMPETITION_NOTES.md).

---

## Known Limitations

1. **5 Hz interpolation and grid error.** Cast positions are interpolated at 5 Hz; a fast peek can plausibly move a cast by roughly one grid cell. `quality != "ok"` rows are dropped, never imputed.
2. **No map geometry.** The 12x12 grid is uniform and ignores walls, elevation and callout names; cells are indices, not tactical locations.
3. **Facing is not landing.** Sectors describe the caster's aim at cast time, not projectile paths, bounces or lineups.
4. **Short-window associations.** Kill conversion (6 s), caster punished (6 s) and ability damage (3 s) are unadjusted for economy, player skill, utility trade or opponent quality.
5. **Operator ledger scope.** Only buy-phase inventory snapshots at `round-ended-freezetime` are counted; dropped Operators, mid-round pickups and trades are not attributed.
6. **One event sample.** `gc_na_2026` is not representative of VCT Championship or other regions.
7. **Low-rate feeds.** 1 Hz series are excluded from the atlas (0 inside `gc_na_2026`; other scopes may differ).
8. **Narrated slide video.** The demo video is a narrated slide deck generated from the bundle and screenshots, not a screen capture of live interaction; Windows SAPI Zira is used for voice.
9. **JetBrains tooling partially complete.** JetBrains Toolbox 3.10.2.0 and PyCharm 2026.3.2 are installed; the JetBrains account login and both promo-code redemptions are done. Opening `02_SourceCode` in PyCharm, Junie usage and IDE screenshots remain pending. `.junie/guidelines.md` is repository configuration, not usage evidence. See [TOOLING_EXPLANATION.md](07_SubmissionPackage/TOOLING_EXPLANATION.md).
10. **Repository and video published; Devpost submission pending.** Public GitHub repository (https://github.com/jackhu24-ship-it/phantom-grid-skyscout) and public YouTube upload (https://youtu.be/rwZr7ELeLiQ) are done. Devpost submission (deadline 2027-01-13 03:00 Taipei) still requires action.

---

## Landing List (for Antigravity)

Maker-side static checks are recorded; formal verification and landing are **completed 2026-12-25** (Rule 291); Devpost submission remains pending.

- [ ] Re-run the pipeline on the local GRID clone (`cd 02_SourceCode; .\run.ps1`) and compare the bundle SHA-256 with `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`.
- [ ] Run the 13 unit tests (`python -X utf8 -m unittest discover -s tests -v`) and record formal Track A/B results.
- [ ] Re-run `scripts/static_audit.py` and `scripts/zip_audit.py ..\10_Releases\skyscout_v0.1.0.zip`; confirm 0 failures, 0 CJK in English deliverables, 0 broken links, 0 raw-data files, 0 files >= 100 MB, 0 promo-code matches.
- [ ] Open `02_SourceCode/web/index.html` from `file://` and via `serve.ps1`; check all five tabs, documented query parameters (including `tab=atlas` and `tab=utility`), rate masking below 5 casts and the non-additive rounds note.
- [ ] Review `04_Slides_PDF/slides.pdf` (9 pages) and play `05_DemoVideo_1440P/skyscout_demo_1440p.mp4` (2560x1440, 30 fps, 161.433 s, audio/A-V sync).
- [ ] Activate JetBrains tooling under the commander's account: redeem the promo codes outside the repo, install an IDE/Junie, perform real work, capture evidence, then rewrite `07_SubmissionPackage/TOOLING_EXPLANATION.md` and the Devpost Tooling Explanation field.
- [x] Upload the demo video to public YouTube (<= 3 minutes): https://youtu.be/rwZr7ELeLiQ
- [x] Create the public GitHub repository (root `LICENSE`, no raw data, no codes, no >100 MB blobs): https://github.com/jackhu24-ship-it/phantom-grid-skyscout
- [ ] Complete the Devpost submission before 2027-01-13 03:00 Taipei; after official confirmation, move the event folder from the mirror sandbox to the G: drive mother-ship event area.

---

## Static Check Record

Recorded in [08_AuditReceipts/static_checks.log](08_AuditReceipts/static_checks.log) by `02_SourceCode/scripts/static_audit.py` (maker-side static and structural checks only; the unit test suite is not executed there and no formal PASS is claimed):

- `py_compile` on all `skyscout/*.py`, `tests/test_core.py` and `scripts/*.py`: OK.
- `node --check 02_SourceCode/web/app.js`: OK.
- JSON parse of `web/data/aggregate.json`, the `aggregate.js` wrapper, `08_AuditReceipts/{pipeline_run,series_audit,summary_stats}.json` and `scripts/narration.json`: OK.
- Bundle SHA-256 matches `pipeline_run.json`; bundle keys, counts and 7 QA gates verified; 13 test methods inventoried by AST (not executed).
- English deliverables CJK scan: 0 CJK characters. Local Markdown links: 0 broken. README: 4 Mermaid diagrams byte-equivalent to `01_Specs/*.mmd`, Table 1 present, 10 drawer links present, cover image link present, required sections present.
- Raw-data extensions (`.zst`, `.zstd`, `.jsonl`, `.parquet`, `.feather`, `.sqlite*`, `.duckdb`, `.db`, `.gz`, archives outside `10_Releases`): 0 files. Files >= 100 MB: 0. JetBrains promo-code strings in repo files: 0 matches (tokens loaded from the external temp note).
- Media metadata: cover PNG 1920x1080; PDF 9 pages 768x432 pt; video h264 2560x1440 30 fps + AAC, 161.433 s.
- Release archive contents verified separately by `scripts/zip_audit.py` (`testzip=None`, entry SHA-256 equals disk, hashes recorded in [10_Releases/RELEASE_NOTES.md](10_Releases/RELEASE_NOTES.md)).

---

## Submission & Links

| Artifact | Link / status |
| :--- | :--- |
| Event / Devpost | https://cloud9.devpost.com - registered, **not yet submitted** |
| Deadline | 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei |
| Public GitHub repository | https://github.com/jackhu24-ship-it/phantom-grid-skyscout |
| Demo video (public YouTube) | https://youtu.be/rwZr7ELeLiQ (`05_DemoVideo_1440P/skyscout_demo_1440p.mp4`, 161.433 s, <= 3 min) |
| Methodology write-up | [07_SubmissionPackage/METHODOLOGY_WRITEUP.md](07_SubmissionPackage/METHODOLOGY_WRITEUP.md) |
| Tooling Explanation | **PENDING JetBrains usage** - [07_SubmissionPackage/TOOLING_EXPLANATION.md](07_SubmissionPackage/TOOLING_EXPLANATION.md) |
| AI-Powered Workflow Story (bonus) | [07_SubmissionPackage/AI_SHOWCASE.md](07_SubmissionPackage/AI_SHOWCASE.md) |
| Devpost field copy | [07_SubmissionPackage/DEVPOST_FIELDS.md](07_SubmissionPackage/DEVPOST_FIELDS.md) |
| Submission checklist | [07_SubmissionPackage/SUBMISSION_CHECKLIST.md](07_SubmissionPackage/SUBMISSION_CHECKLIST.md) |
| Release archive notes | [10_Releases/RELEASE_NOTES.md](10_Releases/RELEASE_NOTES.md) |
| Machine-readable manifest | [match_manifest.yaml](match_manifest.yaml) |

---

## Roadmap

- Activate required JetBrains tooling (PyCharm or WebStorm with Junie / AI Assistant), perform a real SkyScout task and publish honest evidence in the Tooling Explanation.
- Complete Antigravity independent verification, public repository, YouTube upload and Devpost submission.
- Add map geometry and wall/occlusion awareness so sectors and utility effects can be interpreted against real callouts.
- Add planted-spike and economy splits, richer Operator duel context and cross-event validation on additional GRID scopes.
- Optional coach features: multi-team comparison views, annotation layers and lineup planning overlays.

---

## Credits

Built for **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026** (Category 1: VAL/GC) by **Jack Hu** (solo, PHANToM Grid), produced with an OpenCode AI coding agent inside an isolated mirror sandbox using Python 3.12, orjson, zstandard, Pillow, matplotlib, ffmpeg, Windows SAPI (Zira) and headless Chrome. See [AI_SHOWCASE.md](07_SubmissionPackage/AI_SHOWCASE.md) for the workflow story and [TOOLING_EXPLANATION.md](07_SubmissionPackage/TOOLING_EXPLANATION.md) for the pending JetBrains tooling status.

SkyScout is an independent hackathon project and is not affiliated with, sponsored by or endorsed by Riot Games, Cloud9, JetBrains or GRID.
