# SkyScout Live App - Offline Dashboard Guide

SkyScout is the working project for **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026**, Category 1 (VAL/GC).

The dashboard is a static HTML/CSS/JS cockpit in `../02_SourceCode/web/`. It loads one aggregate bundle (`aggregate.js` / `aggregate.json`) and needs **no server, framework, build step or network connection**.

> Status: built in the mirror sandbox. Formal verification, GitHub PUBLIC publication and Devpost submission remain pending Antigravity.

---

## 1. Open it

### Option A - double-click (no server)

1. Open `../02_SourceCode/web/index.html` in Chrome, Edge or Firefox.
2. The page loads `data/aggregate.js`, which assigns `window.SKYSCOUT_DATA` from the same payload as `aggregate.json`.
3. All five tabs work directly from `file://`.

### Option B - local static server

```powershell
cd ..\02_SourceCode
.\serve.ps1              # http://127.0.0.1:8765/
.\serve.ps1 -Port 9000   # optional port
```

With a local server the app first tries `fetch("data/aggregate.json")` and falls back to `data/aggregate.js`.

### What you should see

- Header: **SkyScout** `v0.1.0`, five tabs, and four headline stats: `4,017` rounds, `126,344` qualified casts, `1,062` Operator kills, `885` Operator deaths.
- Default view: **Utility Atlas** for **Cloud9 GC** on its top map, with the selected metric heatmap and sample sizes visible.
- Data scope: `gc_na_2026` (Kickoff 14 + Split 1 59 + Split 2 9 = 82 series, 196 games, 4,017 rounds).
- Bundle SHA-256: `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6` (4,861,670 bytes).

---

## 2. The five tabs

| Tab | Question it answers | What it shows | Sample gate |
| :--- | :--- | :--- | :--- |
| **Utility Atlas** | Where does a team start utility, facing which way, and what happens next? | 12x12 cast-origin heatmap, 8-way dominant facing arrows, five metrics (volume, kill conversion, caster punished, ability damage, win share), cell spotlight and setup table. | Rates hidden and cells hatched below `5` casts. Above the grid, an aggregate-all-abilities row states that rounds are not additive. |
| **Operator Profiler** | Who buys the Operator, on which side and map, and how does it perform? | Team buy-phase ledger, selected player card, K/D, kills per OP round, side split, per-map split and a 10-bin kill-distance histogram (0-100 m). | Profile cards require at least `5` Operator rounds. |
| **Comp Ledger** | Which five-agent compositions does a team win with on each map and side? | Team map/side round baseline compared with observed five-agent comps and their win rates; `low n` tags below 8 rounds; top 60 rows by rounds. | `low n` tag below 8 rounds. |
| **Scouting Brief** | What should a coach prepare for, and what beats it? | Deterministic team report: round baselines, top utility threats, Operator report, composition tendencies and generated counter drills. A **Copy Markdown** button exports the whole brief. | Uses the same gates as the tabs above. |
| **Method & Evidence** | Can I audit the number I am reading? | Metric definitions, grid/sector math, sample gates, QA gate table, event/map coverage and scope notes. | Not applicable. |

### Metric definitions (Utility Atlas)

- **Volume** = qualified casts in the cell.
- **Kill conversion** = share of casts followed by a team kill within `6 s`.
- **Caster punished** = share of casts followed by the caster's own death within `6 s`.
- **Ability damage** = mean damage dealt by the caster with the same ability within `3 s`.
- **Win share** = share of casts that happened in a round won by the caster's team.

Cell = caster position at the cast frame, on a uniform 12x12 grid over the map bounds (`C1·R1` is the first column and first row, not a Riot callout). Sector = the caster's facing direction in eight 45-degree bins (`0 = East`, counter-clockwise). SkyScout **never** plots or claims a landing coordinate.

---

## 3. Screenshots (headless Chrome, 1500x940)

### Utility Atlas - Cloud9 GC, Lotus, Attack

![SkyScout Utility Atlas](shot_utility_atlas.png)

`?tab=atlas&team=Cloud9%20GC&map=lotus&side=0`

### Operator Profiler - Cloud9 GC, marceline

![SkyScout Operator Profiler](shot_operator_profiler.png)

`?tab=operator&opteam=Cloud9%20GC&opplayer=marceline&opmap=lotus`

### Comp Ledger - Cloud9 GC, Lotus

![SkyScout Comp Ledger](shot_comp_ledger.png)

`?tab=comps&compteam=Cloud9%20GC&compmap=lotus`

### Scouting Brief - Cloud9 GC, Lotus

![SkyScout Scouting Brief](shot_scouting_brief.png)

`?tab=brief&briefteam=Cloud9%20GC&briefmap=lotus`

### Method & Evidence

![SkyScout Method and Evidence](shot_method_evidence.png)

`?tab=method`

---

## 4. Query parameters

The dashboard accepts these URL parameters (handy for sharing a specific view):

| Parameter | Values | Tab |
| :--- | :--- | :--- |
| `tab` | `atlas` (alias `utility`), `operator`, `comps`, `brief`, `method` | any |
| `team` | team name, e.g. `Cloud9 GC` | Utility Atlas |
| `map` | map key, e.g. `lotus` | Utility Atlas |
| `side` | `0` (attack), `1` (defense) | Utility Atlas |
| `klass` | ability class key or `all` | Utility Atlas |
| `metric` | `volume`, `conv`, `punish`, `dmg`, `win` | Utility Atlas |
| `ability` | ability id, e.g. `dark-cover`, or `ALL` | Utility Atlas |
| `opteam`, `opplayer`, `opmap` | team name, player id, map key | Operator Profiler |
| `compteam`, `compmap` | team name, map key or `all` | Comp Ledger |
| `briefteam`, `briefmap` | team name, map key | Scouting Brief |

Example: `index.html?tab=atlas&team=Cloud9%20GC&map=lotus&side=0&metric=conv`. The parser accepts both `tab=atlas` and `tab=utility` for the Utility Atlas tab; the other tab tokens are `operator`, `comps`, `brief` and `method`.

---

## 5. A sample read from the delivered bundle

Cloud9 GC on Lotus Attack (all abilities):

- 1,228 qualified casts across 900 ability-rounds in 76 team rounds.
- Top volume abilities: Dark Cover 180 casts, Prowler 131, High Gear 119, Haunt 91, Razorvine 91, Shear 85.
- Dark Cover: 20% kill conversion (36/180), 4% caster punished (7/180), 74% cast-level win share (134/180).

Operator Profiler, marceline (Cloud9 GC):

- 59 Operator rounds out of 402 rounds played (14.7%), 55 kills, 35 deaths, K/D 1.57, 0.93 kills per OP round.
- Kill-distance histogram: `6, 16, 13, 16, 3, 0, 1, 0, 0, 0` across 10 m bins; 20 of 55 kills (36%) at 30 m or farther.

> Remember: rounds are distinct-round counts inside a bucket. Do not add rounds across cells, sectors, abilities or sides.

---

## 6. Static assets and trust boundary

- `index.html`, `style.css`, `app.js`: hand-written, no external scripts, fonts, trackers or network calls.
- `data/aggregate.js`, `data/aggregate.json`: aggregate-only payload produced by `skyscout`.
- Screenshots in this drawer were captured against the delivered bundle with headless Chrome (`--hide-scrollbars --window-size=1500,940 --virtual-time-budget=6000`).
- No raw GRID rows, event frames, per-event coordinates, JetBrains promo codes or secrets are present in `web/`.

Formal acceptance of the live app UI and the aggregate bundle is pending Antigravity. OpenCode does not claim PASS.
