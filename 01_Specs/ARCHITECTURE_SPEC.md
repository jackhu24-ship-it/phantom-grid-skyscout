# SkyScout - Architecture and Data Contract

**Module name:** `skyscout` (PHANToM SkyScout)
**Version:** 0.1.0 (schema 1.0.0)
**Competition:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 - Category 1 (VAL/GC)
**Status:** built in the mirror sandbox; formal testing, GitHub publication and Devpost submission pending Antigravity.

---

## 1. What SkyScout is

SkyScout is an offline Python analysis pipeline plus a static, framework-free web dashboard that turns GRID VALORANT event data into coach-readable scouting material:

- **Utility Atlas** - where a team releases utility, on a 12x12 cell grid per map and side, with an 8-way aim sector and outcome rates (kill conversion, caster punished, ability damage, round win share).
- **Operator Profiler** - who buys the Operator, how often, how it performs by side and map, and how far its kills land.
- **Comp Ledger** - round-win baselines and five-agent composition records per team, map and side with explicit sample sizes.
- **Scouting Brief** - a deterministic, copy-as-Markdown brief that combines the team's top utility threats, Operator report, composition tendencies and counter drills.

## 2. What SkyScout is not

- It is **not** a landing-spot predictor. GRID exposes the player's position and view at cast time; SkyScout plots the **cast origin** and facing sector, never an invented impact point.
- It is **not** a causal model. Conversion, punish and win-share numbers are observed associations inside fixed time windows, without opponent-strength adjustment.
- It is **not** a raw-data redistribution. No event rows, frames, per-event coordinates, player coordinates or full datasets are written to the web bundle or the repository.
- It is **not** a betting, scouting-contract or player-valuation product. It is a hackathon coaching aid built for a single event licence.

## 3. Data contract (inputs and outputs)

### 3.1 Inputs (local only, never committed)

| Input | Location (local clone) | Used for |
| :--- | :--- | :--- |
| Event feeds | `val/events_*_grid.jsonl.zst` | series state, rounds, round winners, kills, operator snapshots, damage events |
| Ability supplements | `val-ability-supplements/*.jsonl.zst` | per-cast 5 Hz/1 Hz interpolated position, view direction, ability id, quality flag |
| Dataset metadata | dataset licence and series index | scope selection and `meta.license_note` |

The pipeline takes `--data-dir` (default `C:\Users\user\stl-grid-data`) and never copies raw files into the event folder.

### 3.2 Bundle `web/data/aggregate.json` (schema 1.0.0)

Top-level keys: `meta`, `teams`, `utility`, `ability`, `operator_players`, `operator_cells`, `comps`, `team_rounds`, `players`.

`meta`:

- `project`, `version`, `schema_version`, `generated_at_utc`
- `scope`: `{id, label, events, requested_series, processed_series, limit}`
- `grid`: `{n: 12, sectors: ["E","NE","N","NW","W","SW","S","SE"], sector_degrees: [0,45,...,315]}`
- `windows`: `{kill_s: 6.0, death_s: 6.0, damage_s: 3.0}`
- `thresholds`: `{min_setup_n: 5, min_operator_rounds: 5}`
- `excluded_low_rate_events`: known low-rate events kept out of the atlas
- `counts`: series, games, rounds, atlas_series, atlas_casts, operator_kills, operator_deaths, operator_kill_cells, operator_death_cells
- `events`: per-event series/games/rounds/atlas_series
- `maps`: per-map bounds `{min_x, min_y, max_x, max_y}` and total casts
- `abilities`: per-ability `{agent, label, class, casts}`
- `qa`: seven structural checks `{ok, detail}`, and `qa_all_ok`
- `license_note`

Compact column arrays (column indexes are stable):

| Key | Columns |
| :--- | :--- |
| `utility` | `[map, side, ability, team, cell, sector, casts, rounds, conv, dmg, deaths, wins]` |
| `ability` | `[map, side, ability, team, casts, rounds, conv, dmg, deaths, wins]` |
| `team_rounds` | `[team, map, side, rounds, wins]` |
| `comps` | `[team, map, side, "agent|agent|...", rounds, wins]` |
| `operator_cells` | `[pid, team, map, cell, "kill"|"death", count]` |

Object rows:

- `teams`: `{name, rounds, wins}`
- `operator_players`: `{pid, name, team, op_rounds, op_kills, op_deaths, rounds_played, dist_hist[10], side: {attacker:[rounds,kills,deaths], defender:[...]}, maps: {map:[rounds,kills,deaths]}, agents: {agent_id: op_rounds}}`
- `players`: `{pid, name, team, rounds_played}`

`rounds` is a count of **distinct rounds** per bucket. It is valid inside one row but must never be summed across cells, sectors or abilities. `casts`, `conv`, `dmg`, `deaths` and `wins` are additive. The browser shows "ability-rounds" when summing per-ability distinct-round counts, and the QA gate compares only additive columns.

### 3.3 Receipts (`08_AuditReceipts/`)

- `pipeline_run.json` - command, scope, counts, QA, output file bytes and SHA-256, runtime, environment, per-series audit rows, excluded low-rate events.
- `series_audit.json` - one row per series: event, teams, maps, games, rounds, rounds_resolved, low_rate, atlas_included, supplement_rows, supplement_ok, atlas_rows, ability_rows, operator_players, dropped_abandoned_rounds, seconds.
- `summary_stats.json` - derived headline numbers used in docs.

## 4. Method definitions

### 4.1 Series and round resolution

- A **game** is a map played inside a series. `seriesState.games` accumulates every game started in the series, so the active game for a snapshot is the **last game that is not finished**, never `games[0]`.
- A round is registered only by `game-started-round` (actor = game id, target = `round-N`, with full state). `round-started-freezetime` duplicates the same transition and is ignored.
- Round winner is read from `team-won-round` (actor = winning team id, target = `round-N`) matched against the current game and round.
- Rounds belonging to games that are absent from the final `seriesState` (abandoned or restarted games) are dropped and counted as `dropped_abandoned_rounds`. Across `gc_na_2026` this removed 16 rounds.
- `rounds_resolved` equals `rounds` for every series in the final run (4,017 total).

### 4.2 Low-rate classification

A supplement feed is treated as low-rate when its event is in the known low-rate list (`VCT Americas - Kickoff 2025`, `VCT Americas - Stage 1 2025`, `VCT Americas - Stage 2 2025` in the starter dataset) or when its frame offsets imply gaps above 600 ms (1 Hz). Low-rate series never contribute atlas casts. `gc_na_2026` contains 0 low-rate series; all 82 series are 5 Hz and atlas-included.

### 4.3 Cast qualification and cell/sector math

- A cast is **qualified** when the supplement row is inside an active game's valid round, `in_grid` is true, `quality == "ok"`, and its ability id is mapped in `ABILITY_META`.
- In `gc_na_2026`: 135,844 supplement rows, 126,344 qualified casts (the rest are out-of-grid or non-ok quality rows).
- **Cell index** (row-major): `col = clamp(floor((x - min_x) / (max_x - min_x) * 12), 0, 11)`, `row = clamp(floor((y - min_y) / (max_y - min_y) * 12), 0, 11)`, `cell = row * 12 + col`. `y` increases from `min_y` to `max_y`. The UI labels cells `C{col+1}·R{row+1}` (1-based internal indices, not Riot callouts).
- **Aim sector**: `angle = atan2(vy, vx)` in degrees modulo 360; `sector = floor(((angle + 22.5) mod 360) / 45)`, giving `0=E, 1=NE, 2=N, 3=NW, 4=W, 5=SW, 6=S, 7=SE` (counter-clockwise, East at 0 degrees). A zero-length or non-finite view vector yields no sector. In the atlas, the displayed arrow is the dominant sector (by cast count) inside that cell.
- The cell is the **cast origin** - the interpolated caster position at the cast frame. The sector is the caster's facing direction. No landing coordinate is computed or implied.

### 4.4 Outcome windows

| Field | Definition | Window |
| :--- | :--- | :--- |
| `conv` (kill conversion) | cast followed by at least one kill by the caster's team (binary per cast) | 6.0 s after cast |
| `deaths` (caster punished) | cast followed by the caster's own death (binary per cast) | 6.0 s after cast |
| `dmg` (ability damage) | sum of damage dealt by the caster with the same ability source (matched on damage event source name) | 3.0 s after cast |
| `wins` (win share) | cast happened in a round won by the caster's team | full round |

`team_rounds` is the ground truth for round counts and wins; `comps` rounds must equal `team_rounds` per team/map/side.

### 4.5 Operator profiling

- `op_rounds` count round snapshots at `round-ended-freezetime` where the player's inventory contains the Operator, resolved against the **active game** in the snapshot.
- `op_kills` are kills whose killer's `weaponKills` delta is `operator`; `op_deaths` are deaths of an Operator holder (resolved from the same round's Operator snapshot).
- Kill **distance** is the Euclidean distance between killer and victim positions at the kill event, binned into ten 10 m bins (`0-10`, `10-20`, ..., `90-100` m, clamped at 9). The median distance is reported as the midpoint of the bin holding the 50th percentile.
- `operator_cells` records kill cells at the **victim's position** and death cells at the **Operator holder's position** on the kill event.

### 4.6 Sample gates

- Utility rates are shown only when a cell (or ability row) has at least `MIN_SETUP_N = 5` casts; otherwise the UI shows `low n` tags or hatched cells and native tooltips.
- Operator profile cards require at least `MIN_OPERATOR_ROUNDS = 5` Operator rounds.
- Compositions are computed for any sample size but rows under 8 rounds carry a `low n` tag; the full ledger is limited to the top 60 rows by rounds in the UI.

## 5. QA gates (fail-closed)

| Gate | Meaning | `gc_na_2026` result |
| :--- | :--- | :--- |
| `utility_rollup_matches_ability` | sum of cell buckets equals ability totals on `[casts, conv, dmg, deaths, wins]` (rounds excluded) | ok, 0 mismatches |
| `unknown_abilities` | every ability id in the bundle maps to an agent/class | ok, `[]` |
| `comps_rounds_match_team_rounds` | composition rounds equal team-round ledger | ok, 0 |
| `operator_kill_cells_le_total` | kill-cell sum does not exceed kill events | ok, `[1062, 1062]` |
| `operator_death_cells_le_total` | death-cell sum does not exceed death events | ok, `[885, 885]` |
| `map_bounds_consistent` | all 12 maps have consistent bounds across games | ok |
| `atlas_series_have_casts` | every atlas series produced at least one cast | ok, `[82, 126344]` |

`qa_all_ok = true` for the final `gc_na_2026` run. This is a build-time structural check, not a formal acceptance verdict.

## 6. File structure

```
20270113_Cloud9_x_JetBrains_Skys_The_Limit_Hackathon/
  01_Specs/                  4 mermaid diagrams, table1 CSV, this spec, competition notes
  02_SourceCode/             skyscout package, tests, web dashboard, scripts, .junie
  03_CoverImage_16x9/        cover_16x9.png (1920x1080)
  04_Slides_PDF/             slides.pdf + SLIDES_NOTES.md
  05_DemoVideo_1440P/        demo MP4 (2560x1440, <=180 s) + DEMO_VIDEO_NOTES.md
  06_LiveApp/                LIVE_APP.md + dashboard screenshots
  07_SubmissionPackage/      write-up, tooling, AI story, Devpost fields, checklist
  08_AuditReceipts/          pipeline_run.json, series_audit.json, summary_stats.json, logs
  09_ChaosReports/           robustness and limitations review
  10_Releases/               skyscout_v0.1.0.zip + release notes
  README.md                  Rule 294 submission README (English, 0% CJK)
  match_manifest.yaml        machine-readable manifest
```

Source tree (`02_SourceCode/`):

```
skyscout/config.py       constants, ability meta, agent roles, counter hints
skyscout/extract.py      feed parser, supplement join, cast cells, operator rows
skyscout/aggregate.py    fragment merge, rollups, QA checks, sha256
skyscout/cli.py          CLI: --scope, --out, --audit-out, --limit
skyscout/__main__.py     python -m skyscout entry
tests/test_core.py       13 unit/synthetic-feed tests (no GRID data needed)
web/index.html           dashboard markup (5 tabs)
web/style.css            dark cockpit theme, responsive, reduced-motion support
web/app.js               vanilla JS rendering, SVG heatmaps, brief export
web/data/aggregate.json  generated aggregate bundle (~4.86 MB)
web/data/aggregate.js    window.SKYSCOUT_DATA wrapper for file:// use
scripts/                 cover/slide/video/audit builders (no secrets, no raw data)
.junie/guidelines.md     JetBrains Junie project guidelines
```

## 7. How to run

```powershell
cd 02_SourceCode
python -m pip install -r requirements.txt
python -X utf8 -m skyscout --scope gc_na_2026 --out web/data --audit-out ../08_AuditReceipts
python -X utf8 -m unittest discover -s tests -v
.\serve.ps1            # http://127.0.0.1:8765
```

Or open `web/index.html` directly: it loads `web/data/aggregate.js`, which sets `window.SKYSCOUT_DATA`. With a local server it falls back to `fetch("data/aggregate.json")`.

## 8. Known limitations

- Cast origins are 5 Hz interpolations with a two-frame bracket; fast peeks can move up to roughly one cell at the grid resolution. `quality != "ok"` rows are dropped rather than imputed.
- The 12x12 uniform grid does not model map geometry, walls, or callouts; cells are internal indices only.
- Sector is facing direction, not a projectile landing vector; flashes, mollies and smokes can curve or bounce, and those effects are not modelled.
- Outcome windows are short and unadjusted; conversion and win-share are descriptive associations. Sample gates reduce, but do not remove, small-sample noise.
- The Operator ledger depends on buy-phase inventory snapshots; dropped Operators or mid-round pickups are not attributed.
- `gc_na_2026` is a Game Changers NA sample; it is not representative of VCT Championship franchises and contains 82 series only.
- JetBrains product usage evidence (PyCharm / Junie / AI credits activation) is pending account login and commander approval in this sandbox; see `07_SubmissionPackage/TOOLING_EXPLANATION.md`.

## 9. Landing checklist (for Antigravity formal review)

- [ ] Run `python -X utf8 -m skyscout --scope gc_na_2026 ...` independently and compare `pipeline_run.json` SHA-256 with the delivered bundle.
- [ ] Run `python -X utf8 -m unittest discover -s tests -v` (13 tests) and record results.
- [ ] Review `README.md` (0% CJK, broken links = 0, Rule 294 sections + Rule 292 seven elements) and `match_manifest.yaml`.
- [ ] Check demo MP4 with `ffprobe` (2560x1440, 30 fps, AAC, <=180 s) and `04_Slides_PDF/slides.pdf` page count.
- [ ] Confirm no raw GRID rows, tokens, JetBrains codes or files over 100 MB in the repository/zip.
- [ ] Complete JetBrains tool usage evidence and redeem the promo codes under the commander's account; keep codes out of the repo.
- [ ] Publish GitHub PUBLIC repo, upload the demo video to YouTube (public), complete Devpost submission fields before 2027-01-12 11:00 AM PT (2027-01-13 03:00 Taipei).
- [ ] After official confirmation, update `TOURNAMENT_INVENTORY_20261221.md` and move the event folder to the G: mother drive per Rule 293.
