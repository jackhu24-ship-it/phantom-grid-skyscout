# Data Integrity and Robustness Audit

**Scope:** SkyScout `0.1.0`, bundle schema `1.0.0`, delivered scope `gc_na_2026`
**Purpose:** maker-side review of data boundaries, arithmetic, sample-size risks and known failure modes before independent verification.
**Status:** internal build-time review only. **No independent PASS is claimed.** Formal tests and acceptance remain pending Antigravity.

---

## 1. Summary

| Area | Finding | Status |
| :--- | :--- | :--- |
| Scope integrity | 82/82 requested series processed; all are 5 Hz; 0 low-rate series in scope | Measured |
| Round resolution | 4,017 rounds registered; 4,017 resolved winners; 16 abandoned/restarted rounds dropped | Measured |
| Ability mapping | 109 abilities mapped; `unknown_abilities = []` | Measured (build-time gate) |
| Additive rollups | Utility cell buckets match ability totals on casts, conv, dmg, deaths, wins; 0 mismatches | Measured (build-time gate) |
| Non-additive counts | `rounds` is distinct per bucket and excluded from QA sums; UI labels "ability-rounds" | Design control; needs UI check |
| Composition totals | Comp rounds match team-round ledger; 0 mismatches | Measured (build-time gate) |
| Operator cell totals | Kill cells 1,062 <= 1,062 kills; death cells 885 <= 885 deaths | Measured (build-time gate) |
| Map bounds | 12 maps consistent across games | Measured (build-time gate) |
| Atlas coverage | All 82 atlas series contribute at least one cast (126,344 total) | Measured (build-time gate) |
| Raw-data boundary | `web/data` contains only aggregate arrays and metadata; no raw rows or per-event coordinates | Inspected by schema and file scan; independent check pending |
| Release / repo hygiene | `.gitignore` excludes `.zst`, `.jsonl`, `.parquet`, `.sqlite`, `.duckdb`, local clones, secrets | Configured; final static scan pending |

---

## 2. What the numbers mean (and do not mean)

### 2.1 Cast origin is not a landing spot

The supplement feed provides an interpolated caster position and view vector at the cast frame. SkyScout maps that position to a 12x12 cell and the view vector to an 8-way sector. It does **not** compute a projectile endpoint, a bounce path or an impact cell. The atlas arrow is the dominant sector inside a cell, not a per-cast trajectory.

**Risk:** a reader may still interpret "where utility starts" as "where utility lands." The UI note, tooltip text, diagram titles and methodology all repeat "cast origin, not landing point." This should be checked visually in the final browser pass.

### 2.2 5 Hz interpolation and grid resolution

At 5 Hz a bracket is 200 ms; interpolation error grows when a player changes direction quickly during a peek or dash. On a uniform 12x12 grid a fast strafe can plausibly move a cast by roughly one cell. Rows with `quality != "ok"` are dropped, never imputed.

**Risk:** cells near boundaries are sensitive to interpolation; trend comparisons across adjacent cells should not be over-interpreted. Aggregating into broader regions or reporting stability across grid sizes is future work, not a current feature.

### 2.3 Short-window outcomes are associations

- Kill conversion: team kill within 6 s after a cast.
- Caster punished: caster's death within 6 s after a cast.
- Ability damage: same-ability damage within 3 s.
- Win share: cast occurred in a round the caster's team won.

No adjustment is made for economy, man advantage, opponent strength, player role or other utility used at the same time. A high conversion rate is not proof that the cast caused the kill. The UI labels these as descriptive rates.

### 2.4 Non-additive rounds

`rounds` counts distinct rounds inside one `(map, side, ability, team, cell, sector)` bucket. The same round can appear in many cells, sectors and abilities. Summing the `rounds` column across rows produces a meaningless number larger than the actual round count.

- QA compares only `casts, conv, dmg, deaths, wins`.
- The Utility Atlas notes that rounds are not additive when all abilities are aggregated.
- Ability rows show "ability-rounds", not global rounds.

**Risk:** a coach exporting the Scouting Brief may manually add rounds across bullets. The brief's "How to read this brief" section should keep the warning; independent UI review should re-check it.

### 2.5 Sample gates

| Gate | Where | Effect |
| :--- | :--- | :--- |
| `min_setup_n = 5` casts | Utility Atlas cells and ability rows | Rates masked and cells hatched below 5 casts |
| `min_operator_rounds = 5` | Operator profile cards | Low-sample players are tagged/excluded from brief Operator notes |
| Composition `low n` below 8 rounds | Comp Ledger | Tag on small comp rows; UI caps at top 60 by rounds |

**Remaining risk:** 5 casts is a very low bar. A 5-cast cell with 2 conversions still shows 40%, now with an honest sample size. The gate prevents silence, not small-sample noise. Consumers must read `n`.

### 2.6 Operator ledger limits

- OP rounds come from inventory snapshots at `round-ended-freezetime` in the active game.
- Kills require the killer's `weaponKills` delta to be `operator`; deaths require the victim to be an Operator holder resolved from the same round snapshot.
- Operators picked up mid-round, dropped and recovered Operators, or snapshot edge cases are not modelled.
- Kill distance is Euclidean between killer and victim at the kill event, binned at 10 m and clamped to the last bin. It is not path distance and ignores elevation.

---

## 3. Data-flow and boundary audit

### 3.1 Raw input boundary

Inputs are read only from the local clone (`C:\Users\user\stl-grid-data` by default, override with `--data-dir` or `STL_DATA_DIR`). The pipeline opens compressed event feeds and supplements, builds fragments in memory, writes aggregate JSON/JS and receipts. It does not write raw rows to `web/` or the event folder.

### 3.2 Published bundle contents

`web/data/aggregate.json` (4,861,670 bytes, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`) contains:

- `meta`: scope, grid, windows, thresholds, excluded low-rate events, counts, events, per-map bounds, abilities, QA, licence note.
- `teams`, `players`, `operator_players`: aggregate team/player totals and per-map/side splits.
- `utility`, `ability`, `team_rounds`, `comps`, `operator_cells`: aggregate columns and counts.

It does **not** contain event timestamps, round-by-round kill logs, positions, view vectors, player coordinates or raw supplement rows. `operator_cells` holds only counts by player id, team, map, cell, and `kill`/`death`.

### 3.3 Secret / promo-code boundary

JetBrains codes are stored in a temp note outside the repository. `.gitignore` excludes `cloud9_jetbrains_codes*`, `.env`, key files and caches. Release packaging and static checks must confirm no code strings appear in repo files or the zip.

### 3.4 Network boundary

The pipeline and dashboard make no outbound requests. Dependencies are present locally. Media scripts call local `ffmpeg`, PowerShell SAPI and headless Chrome; no paid API is used. `$0.00` runtime cost.

---

## 4. Failure modes and mitigations

| Failure mode | Mitigation in current build | Residual risk |
| :--- | :--- | :--- |
| Wrong active game selected | Resolve last unfinished game in final series state; ignore duplicate `round-started-freezetime` | Need independent check against known series |
| Abandoned/restarted rounds counted | Drop rounds of absent games; count 16 dropped; `rounds_resolved == rounds` | Series with unusual state sequences untested outside scope |
| 1 Hz feed pollutes atlas | Known list plus >600 ms gap probe; 0 low-rate series inside `gc_na_2026` | Other scopes (`cloud9`, `all`) may contain low-rate series; operator ledger still uses them |
| Unknown ability id silently drops | Fail-closed QA gate; 0 unknown of 109 mapped | New agents/abilities after dataset snapshot need mapping |
| Cell counts don't sum to ability totals | QA gate on additive columns; 0 mismatches | Non-additive rounds excluded by design |
| Operator cell counts exceed totals | QA gates for kill and death cells | Cell assignment uses victim vs holder position; independent verification pending |
| Tiny samples drive conclusions | Rate masking, hatching, `low n` tags, visible sample sizes | Gate threshold is low; user interpretation still matters |
| UI query parameter inconsistency | During this packaging review, the `tab=atlas` share-link token was found not to be accepted by the initial query parser (only `utility` worked). `web/app.js` was updated to accept both `atlas` and `utility`; `node --check` and browser re-check pending | Independent UI test must confirm all documented share links |
| Release leaks raw data / codes | `.gitignore`, explicit file lists, zip audit script | Independent zip inspection pending |
| Video exceeds 180 s | Builder enforces `MAX_SECONDS = 179.0`, encodes exact frame counts per slide and asserts final duration <= 180 s | Final ffprobe result to be recorded in `DEMO_VIDEO_NOTES.md` |

---

## 5. Verification tiers

- **Synthetic / structural checks (maker side):** unit tests on synthetic feeds; JSON/schema checks; QA gates computed during the real run; file and link scans.
- **Real-data build:** the `gc_na_2026` run processed real local GRID inputs on this machine and produced the bundle and receipts.
- **Independent real-data verification:** **not performed in this build.** Antigravity must re-run the pipeline or validate the bundle, run tests, inspect the UI, PDF, video and release archive, and confirm compliance.

Until that independent stage is complete, every statement in this package should be read as "built and self-checked by the maker", not "formally accepted."

---

## 6. Recommended checks for Antigravity

1. Re-run `python -X utf8 -m skyscout --scope gc_na_2026 --out web/data --audit-out ../08_AuditReceipts` and compare bundle SHA-256 with `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`.
2. Run `python -X utf8 -m unittest discover -s tests -v` (13 tests) and record formal results.
3. Open `web/index.html` from `file://` and via `serve.ps1`; test every documented query parameter, including `tab=atlas` and `tab=utility`.
4. Check that the Utility Atlas hides rates below 5 casts, Operator cards respect 5 OP rounds, and Comp Ledger shows `low n` below 8 rounds.
5. Confirm `rounds` is never presented as an additive total; check the "ability-rounds" wording.
6. Inspect `aggregate.json` keys and column arrays against `01_Specs/ARCHITECTURE_SPEC.md`.
7. Confirm zero `.zst`, `.jsonl`, `.parquet`, `.sqlite`, `.duckdb` files, zero promo-code strings and zero files >= 100 MB in the repo and zip.
8. Validate `slides.pdf` (page count and layout) and the demo MP4 (`ffprobe`: 2560x1440, 30 fps, H.264/AAC, duration <= 180 s, audio present).
9. Re-run `scripts/static_audit.py` and `scripts/zip_audit.py`; review `08_AuditReceipts/static_checks.log` and `SHA256SUMS.txt`.
10. Confirm `README.md` is 0% CJK and satisfies Rule 294 sections and Rule 292's seven elements.
