# AI-Powered Workflow Story

**Working title:** From event feeds to a coach's cockpit: building SkyScout with an AI coding agent under a fail-closed contract

**Entrant:** Jack Hu (solo) - PHANToM Grid
**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Tooling disclosure:** The build used **OpenCode**, an AI coding agent, inside an isolated mirror sandbox. It did **not** use Junie or JetBrains AI because the JetBrains account login, promo-code redemption and IDE installation are still pending. See `TOOLING_EXPLANATION.md`. This story is included as supporting material for the AI-Powered Workflow bonus; whether it qualifies without JetBrains AI usage is a rules question for the organizer/commander.

---

## The short version

A solo entrant did not write SkyScout line by line. The entrant set the product direction and boundaries; an AI coding agent carried the repetitive engineering, from parsing compressed event feeds to rendering 2,560 x 1,440 video frames, while a written contract and a set of fail-closed checks kept it honest.

The result is a working, offline dashboard built around **4,017 rounds**, **126,344 qualified casts**, **80 Operator profiles** and a **4.86 MB aggregate-only data bundle**, with zero raw rows in the published project.

## The problem with "just ask the model"

VALORANT event data is easy to misread. Two traps appear immediately:

1. **The landing-spot trap.** The feed gives the caster's position and view vector at the cast frame. It does not hand over a projectile endpoint. A tool that draws a spot on the map and calls it a "lineup landing" is inventing information.
2. **The aggregate trap.** A cell with 2 casts and 1 kill looks like 50% conversion. A sum of "rounds" across cells double-counts the same round and can exceed the number of rounds played.

Those traps became hard constraints before the agent wrote the pipeline:

- Cells mean **cast origins**, sectors mean **facing direction**, and the UI says so in the atlas note.
- `rounds` is a distinct count per bucket and is never additively rolled up; only casts, conversions, damage, deaths and wins are additive.
- Rates below 5 casts are masked and hatched; Operator profiles need 5 Operator rounds.
- Raw rows never leave the local processing boundary.

## How the work was split

| The human decided | The AI agent executed |
| :--- | :--- |
| Category 1 (VAL/GC) focus; product name SkyScout; solo-entry constraints. | Inspected the GRID starter layout and wrote the extraction and aggregation modules. |
| Cast origin over landing inference; fixed 12x12 grid and 8-way sector; short outcome windows. | Implemented the grid, sector math, active-game resolution, abandoned-round removal and Operator ledger. |
| No raw data in the repo; no paid APIs; zero-cost offline tooling. | Built the aggregate-only bundle, `.gitignore` rules, release checks and SHA-256 receipts. |
| The five-tab cockpit and the need for a copy-ready scouting brief. | Wrote the static HTML/CSS/JS app without a framework, including SVG heatmaps and Markdown export. |
| "Show the sample size" as a design rule. | Added sample gates, `low n` tags, hatched cells, tooltip explanations and a Method & Evidence tab. |
| Package for review, do not claim formal PASS. | Generated the cover, 9-slide PDF, 9-page 1440p narrated demo, documents and release archive; left final verification to Antigravity. |

The human did not micromanage syntax. The agent did not get to redefine the meaning of a number.

## A concrete example: fixing a quiet bug by reading the data model

Early aggregation compared the sum of utility cells with the ability rollup on every column. That check failed whenever `rounds` was included, because a round can appear in several cells or sectors. The tempting fix is to loosen the check. The correct fix was to treat `rounds` as non-additive, compare only the additive columns, and label summed ability-rounds explicitly in the interface. The QA gate now passes with **0 mismatches**, and the UI explains why rounds are not summed.

A similar pattern drove the active-game logic: series snapshots accumulate games, including abandoned or restarted ones. The agent resolved the last unfinished game, registered rounds only through `game-started-round`, dropped 16 abandoned rounds, and made `rounds_resolved == rounds` hold across all 82 series.

## Guardrails that made the AI useful

Without guardrails, an AI agent can produce a polished interface over a wrong number. The guardrails here were:

- **A written contract before code.** `01_Specs/ARCHITECTURE_SPEC.md` defines grid math, sectors, windows, column order and QA gates. Changes are checked against it.
- **Fail-closed QA.** Seven gates must pass before the bundle is written: rollup matches ability totals, no unknown ability ids, comp rounds match team rounds, Operator cell totals do not exceed event totals, map bounds are consistent, and every atlas series has casts.
- **Synthetic-feed unit tests.** The test suite needs no GRID files, so logic is checked without risking data leakage.
- **A single published data shape.** Only aggregate counts and rates reach `web/`; screenshots and video are generated from that aggregate bundle.
- **Separation of build and acceptance.** The agent built and self-checked; independent test execution and submission were explicitly reserved for a separate review platform. The agent was told not to call its own work "PASS".

## What the agent was *not* allowed to do

- It could not commit raw data, archives, `.jsonl`, `.zst` files or JetBrains promo codes.
- It could not claim that JetBrains tools were used when no JetBrains IDE was installed.
- It could not treat internal QA as independent acceptance.
- It could not upload to GitHub, publish video or submit to Devpost; those steps need the required accounts and the review stage.

## Outcome and lessons

SkyScout shipped as a coherent package: pipeline, tests, aggregate bundle, static dashboard, cover, 9-slide deck, 9-page 1440p narrated demo, methodology, tooling note, audit receipts and release archive.

Three lessons stand out for AI-assisted hackathon work:

1. **Write down what a number means before generating the UI.** The cast-origin and non-additive-round rules prevented attractive but false visuals.
2. **Give the agent a veto-proof boundary.** "No raw rows in `web/`" and "fail closed on unknown ability ids" are testable; "make it accurate" is not.
3. **Separate builder from reviewer.** An AI agent is good at producing a complete package and poor at being its own independent auditor. Leaving formal acceptance to a separate stage kept the claims smaller and the evidence stronger.

The next step in the workflow is to activate the required JetBrains tooling (PyCharm, Junie or Air), perform a real task with it, and record that evidence honestly. Until then, this story documents the AI workflow that actually happened, not the one the submission rules prefer.
