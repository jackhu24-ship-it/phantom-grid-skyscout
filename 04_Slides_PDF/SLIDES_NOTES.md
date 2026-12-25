# SkyScout Slide Deck Notes

**File:** `slides.pdf`
**Pages:** 9
**Page size:** 768 x 432 pt (16:9); rendered from 2560x1440 frames and downsampled to 1600x900 per page for PDF output
**File size:** 1,202,060 bytes
**SHA-256:** `55b5b02c415b1fc6f1069a4824fa46604ed23b36aabd3f5a350a97911dc7c875`
**Builder:** `02_SourceCode/scripts/build_slides.py` (Pillow, aggregate bundle + dashboard screenshots, no raw data)

> The PDF pages are image renders (no selectable text layer). Source copy for every slide is listed below and in `02_SourceCode/scripts/narration.json`. Formal layout review remains pending Antigravity.

---

## Slide map

| # | Title | Purpose | Source visuals |
| :-: | :--- | :--- | :--- |
| 1 | **SkyScout - Utility Placement & Operator Scouting Cockpit** | Title, category, headline metrics, feature pills and the C9 GC Lotus Attack cast-origin heat card. | `03_CoverImage_16x9/cover_16x9.png` (heat card crop) |
| 2 | **Raw GRID feeds are rich. Coaching needs shape, not rows.** | Problem framing: what the feed gives, why naive tools fail, SkyScout's design bet, four-stage flow strip. | Text and card layout |
| 3 | **One cockpit, five focused tabs** | Product tour with real dashboard screenshots and sample gates. | `06_LiveApp/shot_*.png` (four tab crops) |
| 4 | **Series-by-series extraction, fail-closed aggregation** | Pipeline architecture, contract moves, bundle schema sizes and non-negotiable invariants. | Text and flow layout |
| 5 | **Where utility starts - and what happens next** | Utility Atlas screenshot, cast-origin vs landing explanation, five metrics, sample read. | `shot_utility_atlas.png` |
| 6 | **Who buys the Operator, and how it actually performs** | Operator Profiler screenshot, OP round / K/D / distance metrics and marceline sample read. | `shot_operator_profiler.png` |
| 7 | **From round baselines to a copy-ready counter plan** | Comp Ledger and Scouting Brief side by side with Cloud9 GC Lotus numbers. | `shot_comp_ledger.png`, `shot_scouting_brief.png` |
| 8 | **Honest numbers, guarded by seven build-time gates** | Evidence slide: run counts, 7 QA gates, data-boundary numbers and a disclaimer that QA is not independent acceptance. | Text and table layout |
| 9 | **Built for a hackathon, explicit about its edges** | Known limits and next steps (JetBrains activation, independent verification, media/submission, model extensions). | Text layout |

---

## Key facts used on the slides

- Scope `gc_na_2026`: 82 series, 196 games, 4,017 rounds, all 5 Hz.
- 126,344 qualified casts across 109 mapped abilities and 12 maps; 0 unknown abilities.
- Operator ledger: 80 players, 1,527 Operator rounds, 1,062 kills, 885 deaths.
- 135,844 supplement rows read; 16 abandoned/restarted rounds dropped.
- Bundle: 4,861,670 bytes; SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`.
- Full run: 324.77 s in one process on the build machine; `$0.00` spend.
- Cloud9 GC on Lotus: Attack 53-23 (69.7%, 76 rounds), Defense 33-38 (46.5%, 71 rounds); Attack all-ability atlas 1,228 casts in 900 ability-rounds.
- Top Cloud9 GC Lotus Attack abilities: Dark Cover 180, Prowler 131, High Gear 119, Haunt 91, Razorvine 91, Shear 85.
- Dark Cover sample: 36/180 conversion (20%), 7/180 punished (4%), 134/180 win share (74%).
- marceline: 59 Operator rounds in 402 rounds (14.7%), 55 K / 35 D, 1.57 K/D, 0.93 kills per OP round, 20/55 kills at 30 m or farther.

---

## Rebuild

```powershell
cd 02_SourceCode
python -X utf8 scripts\build_slides.py
```

The builder writes `04_Slides_PDF/slides.pdf` and stores the 9 full-resolution frames under the temp working directory (`SKYSCOUT_MEDIA_TMP/frames`), which the video builder reuses. Output is deterministic for a given `web/data/aggregate.json` and screenshot set.

## QA performed by maker

- 9 pages, 16:9 page boxes (768 x 432 pt).
- Contact sheet visually reviewed (all 9 slides rendered, no clipped text observed in spot checks).
- Numeric values cross-checked against `web/data/aggregate.json` and `08_AuditReceipts/summary_stats.json`.
- No raw GRID rows or event coordinates are embedded.

Independent layout review, typography review and acceptance are pending Antigravity.
