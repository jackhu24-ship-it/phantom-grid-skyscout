# SkyScout - Methodology Write-up

**Category 1 (VAL/GC): Utility Placement & Ability Analysis Engine + Operator Tendency & Sniper Profiler**

**Entrant:** Jack Hu (solo) - PHANToM Grid
**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Project version:** SkyScout `0.1.0`, bundle schema `1.0.0`
**Delivered scope:** `gc_na_2026` - Game Changers NA 2026 (Kickoff, Split 1, Split 2), 82 series, 196 games, 4,017 rounds

> Delivery status: produced in the mirror sandbox. Independent verification, public repository publication, YouTube upload and Devpost submission are pending Antigravity under the team's Rule 291/293 workflow. All numbers below are build-time results from the delivered bundle and its receipts.

---

## 1. Problem

VALORANT coaches and analysts can get raw event feeds, but a feed does not answer the questions asked in a scouting block:

1. **Where** does a team start its utility, and in which direction is the caster facing?
2. **What happens next?** Does the cast convert to a kill, get the caster punished, deal meaningful damage, or sit inside a won round?
3. **Who buys the Operator**, on which side and map, and from how far do those kills land?
4. **Which five-agent compositions** does a team actually win with, compared with its round baseline?
5. **What should an opponent prepare for**, and how can that be exported into a coaching note in one click?

Most raw-data tools fail this use case in one of two ways: they dump rows that are hard to read and may violate the dataset licence, or they invent a "landing spot" that the data does not contain. SkyScout deliberately avoids both.

---

## 2. Data and scope

| Item | Value |
| :--- | :--- |
| Source | GRID Cloud9 x JetBrains hackathon starter dataset, local clone only |
| Scope | `gc_na_2026`: Game Changers NA 2026 - Kickoff (14 series), Split 1 (59), Split 2 (9) |
| Series / games / rounds | 82 / 196 / 4,017 |
| Feeds used | `val/events_*_grid.jsonl.zst`, `val-ability-supplements/*.jsonl.zst`, series index and map bounds |
| Feed rate | All 82 delivered series are 5 Hz; 0 low-rate series inside this scope |
| Supplement rows read | 135,844 |
| Qualified casts | 126,344 |
| Teams / maps / abilities | 26 / 12 / 109 |
| Operator players / Operator rounds | 80 / 1,527 |
| Operator kills / deaths | 1,062 / 885 |
| Abandoned or restarted rounds dropped | 16 |

The dataset is licensed only for this hackathon project and may not be redistributed. SkyScout therefore treats raw event feeds as an input boundary that never leaves the local pipeline. No raw event rows, frames, per-event coordinates or archives are written to `web/`, the repository or the release archive. Only aggregate counts, grid cells, facing sectors, rates and QA receipts are published.

A supplement row becomes a **qualified cast** only when it falls inside an active game's valid round, `in_grid` is true, `quality == "ok"`, and its ability id is mapped in the project's ability table. Rows failing these conditions are dropped, not imputed.

---

## 3. Pipeline

### 3.1 Series and round resolution

GRID series-state snapshots accumulate games across a series. SkyScout resolves the **active game** as the last game that is not finished, rather than assuming the first game object. Rounds are registered only by the `game-started-round` transition; the duplicate `round-started-freezetime` transition is ignored. Round winners come from `team-won-round` matched to the active game and round.

Rounds that belong to games absent from the final series state (abandoned or restarted games) are removed and counted. In `gc_na_2026`, 16 such rounds were dropped and `rounds_resolved` equals `rounds` for every series (4,017 total).

### 3.2 Low-rate classification

A supplement feed is classified as low-rate when its event is on the known low-rate list or when frame offsets imply gaps above 600 ms (1 Hz). Low-rate series never contribute casts to the Utility Atlas; they can still contribute Operator and composition statistics. All 82 series in `gc_na_2026` are 5 Hz and atlas-included.

### 3.3 Cast origin and aim sector

The core choice of SkyScout is to report what the feed actually contains: the **caster's position at the cast frame** and the **caster's facing direction**.

- **Grid:** each map's bounding box is divided into a uniform 12x12 grid. Column and row are computed from the cast position, clamped to `0..11`, and flattened row-major to `cell = row * 12 + col`. `y` increases from the map minimum to maximum. UI labels such as `C1·R1` are internal indices, not Riot callouts.
- **Aim sector:** the view vector's angle is computed with `atan2(vy, vx)` and binned into eight 45-degree sectors, counter-clockwise from East: `E, NE, N, NW, W, SW, S, SE` (0, 45, ..., 315 degrees). A zero-length or non-finite vector yields no sector.

The grid is coarse on purpose: it is readable at a glance, hides precise per-event positions, and is robust enough for small samples. The arrow in the atlas is the dominant sector (by cast count) inside a cell. It is **not** a projectile endpoint.

### 3.4 Outcome windows

Each qualified cast is linked to four descriptive outcomes:

| Metric | Definition | Window |
| :--- | :--- | :--- |
| Kill conversion (`conv`) | binary: cast followed by at least one kill by the caster's team | 6.0 s after cast |
| Caster punished (`deaths`) | binary: cast followed by the caster's own death | 6.0 s after cast |
| Ability damage (`dmg`) | damage dealt by the caster with the same ability source | 3.0 s after cast |
| Win share (`wins`) | cast occurred in a round won by the caster's team | full round |

These are unadjusted associations in short windows. They answer "what tended to happen after this cast?", not "what did this cast cause?".

### 3.5 Operator Profiler

- **Operator rounds** come from round snapshots at `round-ended-freezetime` where the player's inventory contains the Operator, resolved against the active game.
- **Operator kills** are kill events where the killer's `weaponKills` delta is `operator`; **Operator deaths** are deaths of an Operator holder resolved from the same round snapshot.
- **Kill distance** is the Euclidean distance between killer and victim at the kill event, binned into ten 10 m bins from 0-10 m to 90-100 m. Skyscout reports the histogram and the median bin midpoint.
- **Side and map splits** carry OP rounds, kills and deaths per bucket.

### 3.6 Compositions and Scouting Brief

The Comp Ledger compares observed five-agent compositions against the team's map/side round baseline from the team-round ledger. Rows under 8 rounds carry a `low n` tag and the UI shows at most the top 60 rows by rounds.

The Scouting Brief is deterministic: it uses the same gated aggregate rows to list team round baselines, top utility threats with sample sizes, Operator notes for players above the gate, composition tendencies and generated counter drills. A coach can copy the whole brief as Markdown. No language model is called at runtime, so the same bundle always produces the same brief.

---

## 4. System architecture

```
Local GRID feed (never committed)
        |
        v
extract.py  --  one series at a time: active game, rounds, winners,
        |       Operator snapshots, qualified casts -> cell + sector
        v
aggregate.py --  merge fragments, build rollups, run 7 QA gates,
        |       compute SHA-256 receipt
        v
web/data/aggregate.json + aggregate.js  (4,861,670 B)
        |
        v
Static dashboard (HTML/CSS/JS, no framework)
  Utility Atlas | Operator Profiler | Comp Ledger | Scouting Brief | Method & Evidence
```

The bundle is a compact column schema:

- `utility`: `[map, side, ability, team, cell, sector, casts, rounds, conv, dmg, deaths, wins]` - 78,052 rows.
- `ability`: `[map, side, ability, team, casts, rounds, conv, dmg, deaths, wins]` - 6,556 rows.
- `team_rounds`: `[team, map, side, rounds, wins]` - 304 rows.
- `comps`: `[team, map, side, "a|b|c|d|e", rounds, wins]` - 476 rows.
- `operator_cells`: `[pid, team, map, cell, "kill"|"death", count]` - 1,737 rows.
- Object rows for `operator_players` (80), `players` (125) and `teams` (26), plus metadata, map bounds and QA status.

`rounds` is a **distinct-round count inside one bucket**. It is valid in that row and must never be summed across cells, sectors or abilities. Additive columns are `casts`, `conv`, `dmg`, `deaths` and `wins`. The UI labels sums of per-ability distinct-round counts as "ability-rounds" and states the non-additivity next to the atlas.

---

## 5. Honesty and QA

### 5.1 Sample gates

- Utility rates are shown only at `>= 5` casts per cell or ability row. Below that, rates are masked and cells are hatched in the atlas.
- Operator profile cards require at least `5` Operator rounds.
- Composition rows below 8 rounds are tagged `low n`.

### 5.2 Build-time QA gates

Seven fail-closed structural gates run before the bundle is written. In the delivered run all seven pass (`qa_all_ok = true`):

| Gate | Result in `gc_na_2026` |
| :--- | :--- |
| `utility_rollup_matches_ability` | 0 mismatches on additive columns |
| `unknown_abilities` | `[]` - 109 abilities mapped |
| `comps_rounds_match_team_rounds` | 0 mismatches |
| `operator_kill_cells_le_total` | `1,062 <= 1,062` |
| `operator_death_cells_le_total` | `885 <= 885` |
| `map_bounds_consistent` | 12 maps consistent |
| `atlas_series_have_casts` | 82 series / 126,344 casts |

These are **build-time internal consistency checks**. They are not an independent audit and they do not establish causality. Formal test execution, acceptance, repository publication and submission belong to the separate Antigravity review under Rule 291.

### 5.3 Determinism and cost

- Offline Python 3.12 pipeline; dependencies are `orjson==3.12.0` and `zstandard==0.25.0`.
- Single process, 82 series processed in 324.77 s on the build machine, within the 16 GB RAM budget.
- No paid API calls; `$0.00` runtime cost.
- Output bundle SHA-256: `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`.

---

## 6. What the delivered data shows (examples)

### 6.1 Cloud9 GC on Lotus, Attack side

- Team round record: **53-23** (69.7%) across 76 attack rounds; defense side 33-38 (46.5%) across 71 rounds.
- 1,228 qualified casts across 900 ability-rounds.
- Top volume abilities: **Dark Cover** 180 casts, **Prowler** 131, **High Gear** 119, **Haunt** 91, **Razorvine** 91, **Shear** 85.
- **Dark Cover**: 36 kills converted, 20% conversion, 7 casts punished (4%), 134 wins / 180 casts (74% cast-level win share).
- **Prowler**: 25 conversions (19%), 5 punished (4%), 95 / 131 win share (73%).

These are descriptive rates for a single team-map-side slice. They show how the atlas makes a sample readable (and how the gate protects low-count cells); they do not prove that a particular lineup or cast won the round.

### 6.2 Operator Profiler: marceline (Cloud9 GC)

- 59 Operator rounds out of 402 rounds played (14.7%).
- 55 Operator kills, 35 Operator deaths, K/D 1.57, 0.93 kills per Operator round.
- Kill-distance bins (10 m each): `6, 16, 13, 16, 3, 0, 1, 0, 0, 0`; 20 of 55 kills (36%) at 30 m or farther; median in the 20-30 m bin.

This illustrates the "sniper profiler" side of the category: usage rate, lethality, survival and range profile are reported together rather than as a single highlight clip.

---

## 7. Known limitations

1. **Interpolation and grid error.** Cast positions come from 5 Hz interpolation. A fast peek can move roughly one grid cell at this resolution. `quality != "ok"` rows are dropped rather than modelled.
2. **Geometry is not modelled.** The 12x12 grid ignores walls, elevation and callout names. Cells are indices, not tactical locations.
3. **Facing is not landing.** Sector is the caster's aim at cast time, not a projectile path. Bounces, curves, flashes through geometry and smoke lineups require map-aware modelling that SkyScout does not claim.
4. **Short-window associations.** Kill conversion, caster punishment and damage use fixed 6 s / 6 s / 3 s windows and are unadjusted for economy, player skill, utility trade or opponent quality.
5. **Operator ledger scope.** Only buy-phase inventory snapshots at `round-ended-freezetime` are counted. Dropped Operators, mid-round pickups and Operator trades are not attributed.
6. **One event sample.** `gc_na_2026` covers 82 Game Changers NA series. It is not representative of VCT Championship or other regions.
7. **Low-rate feeds.** 1 Hz series are excluded from the Utility Atlas because they cannot support 5 Hz cast-origin resolution.
8. **Tooling status.** The required JetBrains tool usage evidence is pending: the promo codes require the commander's JetBrains account and no JetBrains IDE or Junie runtime is installed on the build machine. The repository includes `.junie/guidelines.md` as project configuration, but it is not represented as usage evidence. See `TOOLING_EXPLANATION.md`.

---

## 8. Reproducibility

From `02_SourceCode/`:

```powershell
python -m pip install -r requirements.txt
.\run.ps1
python -X utf8 -m unittest discover -s tests -v
.\serve.ps1
```

Or open `web/index.html` directly. Expected bundle SHA-256: `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`. The build writes receipts to `../08_AuditReceipts/pipeline_run.json` and `series_audit.json`. Unit tests use synthetic feeds and require no GRID data.

---

## 9. Responsible use and licence

- The GRID dataset remains subject to its hackathon licence. This repository publishes only aggregate counts and rates for this hackathon entry; it is not a redistribution of the dataset.
- No personal data is collected, no paid external model is called and no network request is made by the pipeline or dashboard.
- SkyScout is an independent hackathon project. It is not affiliated with, sponsored by or endorsed by Riot Games, Cloud9, JetBrains or GRID.
- Promo codes and credentials are kept outside the repository and are excluded from the release archive.
