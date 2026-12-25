# Devpost Submission Fields - Paste-ready Copy

**Status:** draft for the commander / Antigravity. Nothing submitted to Devpost yet. Replace the bracketed pending links only after the corresponding steps are done.

---

## Project identity

| Devpost field | Value |
| :--- | :--- |
| Project name | **SkyScout - Utility Placement & Operator Scouting Cockpit** |
| Tagline (short) | **See the origin. Coach the round.** Offline VAL/GC utility maps, Operator profiles and a copy-ready scouting brief from GRID event feeds. |
| Category | **VAL/GC** - Utility Placement & Ability Analysis Engine + Operator Tendency & Sniper Profiler |
| Team | Solo entrant: **Jack Hu** (PHANToM Grid) |
| Country / eligibility | Taiwan; solo entrant (already registered on Devpost) |
| Built with | Python 3.12, orjson, zstandard, HTML5, CSS3, vanilla JavaScript, SVG, Pillow, matplotlib, ffmpeg, Windows SAPI (Zira), headless Chrome, GRID hackathon dataset |
| Working project URL | https://github.com/jackhu24-ship-it/phantom-grid-skyscout |
| Local run | Open `02_SourceCode/web/index.html` or run `02_SourceCode/serve.ps1`; rebuild from a local GRID clone with `02_SourceCode/run.ps1` |
| Demo video URL | https://youtu.be/rwZr7ELeLiQ |
| Code repository URL | https://github.com/jackhu24-ship-it/phantom-grid-skyscout |
| Tooling Explanation | See `07_SubmissionPackage/TOOLING_EXPLANATION.md`. JetBrains account login and promo-code redemption completed (All Products Pack + AI Ultimate). Installed JetBrains Toolbox 3.10.2.0, PyCharm 2026.3.2, and Junie plugin (`org.jetbrains.junie`) via JetBrains CLI. Created PyCharm project config (`02_SourceCode/.idea/`) and ran project tests (`python -X utf8 -m unittest discover -s tests -p "test_*.py" -v`, 13/13 OK) plus static/archive audits (36/36, 10/10). Evidence: `07_SubmissionPackage/jetbrains_evidence/`. No promo codes or secrets included. |

---

## 1. Inspiration (short answer)

Raw VALORANT event feeds are rich, but a coach on a scouting deadline does not need rows. They need to know where a team starts utility, which way the caster is looking, who buys the Operator and how it performs, which compositions actually win rounds, and what to prepare for next. We also saw a common failure mode in utility tools: they draw a "landing spot" that the data does not contain. SkyScout was designed around what the feed can actually support: cast origins, facing sectors and short-window outcomes.

## 2. What it does

SkyScout is an offline Python pipeline plus a framework-free static web cockpit with five tabs:

- **Utility Atlas** - for any team, map, side, ability or ability class, a 12x12 heatmap of cast origins with an 8-way dominant facing arrow and five metrics: cast volume, kill conversion, caster punished, ability damage and cast-level win share. Cells with fewer than 5 casts are hatched and their rates are masked.
- **Operator Profiler** - buy-phase Operator usage by team, player, side and map: OP rounds, kills, deaths, K/D, kills per OP round and a ten-bin killer-to-victim distance histogram (0-100 m).
- **Comp Ledger** - a team's map/side round baseline beside its observed five-agent compositions, with `low n` tags and explicit sample sizes.
- **Scouting Brief** - a deterministic, one-click Markdown export combining round baselines, top utility threats, Operator notes and generated counter drills.
- **Method & Evidence** - definitions, QA gates, event coverage and limits in the same static app, so a coach can audit the number they are reading.

The delivered bundle covers Game Changers NA 2026: 82 series, 196 games, 4,017 rounds, 126,344 qualified casts, 80 Operator players and 1,527 Operator rounds.

## 3. How we built it

The pipeline is pure Python 3.12 with two data dependencies (`orjson`, `zstandard`). It scans a local GRID starter clone one series at a time, resolves the active game from the final series state, registers rounds only through `game-started-round`, drops abandoned or restarted games, resolves round winners, reads Operator inventory snapshots at the end of freeze time, and joins 5 Hz ability supplements.

Each qualified cast (`in_grid`, `quality == "ok"`, mapped ability) is converted to a 12x12 cast-origin cell and one of eight 45-degree facing sectors. Outcomes are measured in fixed windows: team kill within 6 s, caster death within 6 s, same-ability damage within 3 s, and round win over the full round. Operator kills use the `weaponKills` delta equal to `operator`; kill distance is binned at 10 m resolution.

Series fragments merge into a compact column-oriented aggregate bundle (`aggregate.json`, 4,861,670 bytes, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`). Seven fail-closed QA gates run before writing. The dashboard is hand-written HTML/CSS/JS with SVG rendering and no external libraries; it loads `aggregate.js` directly from `file://` and falls back to `fetch("data/aggregate.json")` under a local server.

The cover, 9-slide PDF and 9-page 1440p narrated demo video were generated from the aggregate bundle and dashboard screenshots. No raw GRID rows appear in the web bundle, repository or release zip.

## 4. Challenges we ran into

- **Not inventing a landing point.** The feed exposes the caster's position and view at cast time, not where a projectile ends up. We committed to cast origins and facing sectors, and stated it in the interface and methodology.
- **Non-additive rounds.** A round can appear in several cells, sectors and abilities. Summing `rounds` across rows double-counts. We kept rounds as distinct counts per bucket, compared only additive columns in QA, and label summed ability rows "ability-rounds" in the UI.
- **Real-world series state.** Series snapshots accumulate games, including abandoned or restarted ones. Choosing `games[0]` or trusting duplicate round-start signals produced wrong attribution. Resolving the last unfinished game and dropping 16 abandoned rounds made `rounds_resolved == rounds` across all 82 series.
- **Small samples.** Early cells with 1-2 casts looked dramatic. We added gates: rates hidden below 5 casts, Operator cards requiring 5 Operator rounds, `low n` tags on small comp samples and hatched cells.
- **Keeping the package honest.** QA gates check internal arithmetic and schema consistency; they do not prove causality. We kept those claims separate and left independent acceptance to a separate review stage.

## 5. Accomplishments we are proud of

- A complete, reproducible 82-series aggregate run in 324.77 s, offline and `$0.00`, with seven QA gates passing on additive columns and zero unknown ability ids among 109 mapped abilities.
- A single static cockpit that works without a build step, server or network, with sample sizes visible on screen.
- An aggregate-only trust boundary: 0 raw event rows published, verifiable from the bundle schema, `.gitignore` and release audit.
- A full 10-drawer package: specs, source, 1920x1080 cover, 9-slide PDF, 2560x1440 narrated demo video, live app screenshots, submission write-up, audit receipts, robustness review and release archive.

## 6. What we learned

- Define the meaning of a number before designing the chart. The cast-origin rule prevented a polished but false visual.
- A written data contract plus fail-closed checks is more valuable to an AI-assisted workflow than vague instructions like "make it accurate".
- Separating the builder from the independent reviewer keeps claims smaller and evidence stronger.
- Required tooling is part of the product, not paperwork. JetBrains account activation must be planned into the build schedule rather than left to the final packaging step.

## 7. What's next

- Activate the required JetBrains tooling (PyCharm/WebStorm, Junie or Air), use it on a real SkyScout task and publish honest evidence in the Tooling Explanation.
- Independent verification of the pipeline, tests, PDF, video and release archive; public repository; YouTube upload; Devpost submission.
- Model extensions: map geometry and walls, planted-spike and economy splits, richer Operator duel context, and cross-event validation on additional GRID scopes.
- Optional second-phase UI: lineup planning overlays, coach annotations and multi-team comparison views.

## 8. Built With

`python` `orjson` `zstandard` `html5` `css3` `javascript` `svg` `pillow` `matplotlib` `ffmpeg` `sapi` `headless-chrome` `grid-dataset`

## 9. Try it out / links

| Item | Link |
| :--- | :--- |
| Public repository | https://github.com/jackhu24-ship-it/phantom-grid-skyscout |
| Demo video (YouTube) | https://youtu.be/rwZr7ELeLiQ |
| Cover image | `03_CoverImage_16x9/cover_16x9.png` in the repository |
| Slides | `04_Slides_PDF/slides.pdf` in the repository |
| Methodology | `07_SubmissionPackage/METHODOLOGY_WRITEUP.md` in the repository |

## 10. Additional information to paste if a field is provided

> SkyScout is an independent hackathon project and is not affiliated with or endorsed by Riot Games, Cloud9, JetBrains or GRID. It uses the GRID Cloud9 x JetBrains hackathon dataset under its hackathon licence and publishes only aggregate counts and rates. No raw event rows, per-event coordinates, credentials or promo codes are included in the repository or release archive. Status at packaging: independently verified by Antigravity (13/13 unit tests, 36/36 static checks, 10/10 archive checks); public repository publication (https://github.com/jackhu24-ship-it/phantom-grid-skyscout) and YouTube upload (https://youtu.be/rwZr7ELeLiQ) are done; Devpost submission is pending.

---

## Pending items before pressing Submit

1. JetBrains tooling evidence completed (factual): account login + promo-code redemption + Toolbox/PyCharm/Junie install + `.idea` project config + test run evidence. See `TOOLING_EXPLANATION.md`.
2. Public GitHub repository with root `LICENSE` and clean history (no raw data, no codes, no >100 MB blobs): **DONE** - https://github.com/jackhu24-ship-it/phantom-grid-skyscout.
3. Public YouTube upload of `skyscout_demo_1440p.mp4` (2560x1440, 30 fps, H.264/AAC, 161.433 s, under 3 minutes): **DONE** - https://youtu.be/rwZr7ELeLiQ.
4. **DONE** - every `[PENDING]` placeholder in `README.md` / `match_manifest.yaml` / this file has been replaced.
5. Antigravity independent tests completed 2026-12-25 (13/13 unit tests, 36/36 static checks, 10/10 archive checks); final submission review and Devpost submission before the deadline: 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei.
