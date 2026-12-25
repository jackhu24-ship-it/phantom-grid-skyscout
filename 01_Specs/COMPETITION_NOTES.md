# Competition Notes - Cloud9 x JetBrains: Sky's The Limit Hackathon 2026

## Event identity

| Field | Value |
| :--- | :--- |
| Event | Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 |
| Platform | Devpost - https://cloud9.devpost.com |
| Hosts | Cloud9 and JetBrains |
| Solo entrant | Jack Hu (registered 2026-12-22; not yet submitted) |
| Submission deadline | 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei |
| Judging | 2027-01-27 to 2027-02-03 (per Devpost schedule snapshot) |
| Entry status | Registered, project built in mirror sandbox, submission pending |
| Data source | GRID Cloud9 x JetBrains hackathon starter dataset (local clone at `C:\Users\user\stl-grid-data`) |

## Categories and prizes

Three categories, each with a Best prize of $6,000 and a Runner-up prize of $2,000, plus one Bonus prize of $1,000 for the Best AI-Powered Workflow Story.

1. **VAL/GC** - VALORANT and Game Changers: Utility Placement & Ability Analysis Engine and Operator Tendency & Sniper Profiler. **Selected track.**
2. **LoL** - League of Legends track. Not selected.
3. **Event Mini Game** - not selected.

Judging criteria: Technological Implementation, Design, Potential Impact, Quality of the Idea, Presentation.

## Submission requirements (Devpost)

- Working Project (the dashboard and pipeline in this package).
- Code Repository - public GitHub/GitLab/Bitbucket repository with root LICENSE (encouraged evidence: `.idea`, `.junie`, `.air` usage).
- Demo Video - public YouTube upload, 3 minutes or less.
- Methodology Write-up.
- Tooling Explanation - how JetBrains tools were used.
- Bonus: AI-Powered Workflow Story (optional, separate $1,000 prize).

## Mandatory JetBrains tooling

Entrants must use at least one JetBrains tool (IDE, Air, Junie) and explain it in the Tooling Explanation. Promo codes received by email (All Products Pack and AI Ultimate, each 2 months) are stored **outside the repository** at `C:\Users\user\AppData\Local\Temp\opencode\cloud9_jetbrains_codes_DO_NOT_COMMIT.txt` and must never be committed. AI Ultimate requires an existing IDE / All Products Pack / trial / EAP entitlement; student licences do not qualify. Redemption needs the commander's JetBrains account login and is pending.

## Data licence and responsible use

- The GRID dataset is licensed solely for use in this hackathon project. It may not be used for commercial purposes, model training outside the project, re-identification, or redistribution.
- Raw GRID events, frames, per-event positions, and full datasets must not be submitted or published. Aggregate results, charts, screenshots and small illustrative excerpts are allowed.
- SkyScout publishes only aggregate counts and rates. Per-event coordinates never leave the local processing boundary. Cells are internal grid indices, not Riot callouts.
- Riot Games developer policies apply to any derived content. SkyScout is not affiliated with or endorsed by Riot Games, Cloud9, JetBrains or GRID.
- The pipeline is offline and zero-cost; no paid API calls are made and no personal data is processed.

## Current evidence snapshot (gc_na_2026)

| Metric | Value |
| :--- | :--- |
| Scope | Game Changers NA 2026: Kickoff 2026 (14 series) + Split 1 2026 (59) + Split 2 2026 (9) |
| Series processed | 82 of 82 (all 5 Hz, all atlas-included) |
| Games / rounds | 196 games, 4,017 rounds, 4,017 resolved winners |
| Qualified casts | 126,344 of 135,844 supplement rows |
| Abandoned/restarted rounds dropped | 16 |
| Operator kills / deaths | 1,062 / 885 across 80 Operator players and 1,527 Operator rounds |
| Maps / abilities / teams | 12 maps, 109 abilities, 26 teams |
| Bundle | `web/data/aggregate.json`, 4,861,670 bytes, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6` |
| Full-run runtime | 324.77 s (single process) |
| QA | 7/7 build-time gates ok (`qa_all_ok = true`) |

## Open items before submission

1. JetBrains account login, code redemption and real JetBrains tool usage evidence (PyCharm / Junie / AI credits) - commander account needed.
2. YouTube public upload of the 1440p demo video - no upload credentials on this machine; MP4 and notes are ready.
3. GitHub PUBLIC repository creation and push - Rule 291/293 reserves publication and submission for Antigravity after formal testing.
4. Devpost final submission before the deadline - pending Antigravity.
