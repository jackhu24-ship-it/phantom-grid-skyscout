# Devpost Submission Checklist - SkyScout

**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Entrant:** Jack Hu (solo, PHANToM Grid) - Devpost registration completed 2026-12-22
**Category:** Category 1 (VAL/GC) - Utility Placement & Ability Analysis Engine + Operator Tendency & Sniper Profiler
**Deadline:** 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei
**Status:** package built and statically self-checked; **not submitted** to Devpost. JetBrains tooling evidence is completed (factual): account login, promo-code redemption, Toolbox/PyCharm/Junie installed, `.idea` project config created, tests run (13/13 OK). YouTube uploaded: https://youtu.be/rwZr7ELeLiQ; GitHub PUBLIC: https://github.com/jackhu24-ship-it/phantom-grid-skyscout.

> Do not press **Submit** on Devpost while any mandatory item below is unchecked. Mandatory fields marked BLOCKER can make the entry ineligible if skipped.

---

## 1. Mandatory Devpost requirements

| # | Requirement | Status | Evidence / next action |
| :-: | :--- | :--- | :--- |
| 1 | Working Project | **READY for verification** | Offline dashboard in `02_SourceCode/web/` (5 tabs); pipeline in `02_SourceCode/skyscout/`; screenshots in `06_LiveApp/`; guide in `06_LiveApp/LIVE_APP.md` |
| 2 | Code Repository - public GitHub/GitLab/Bitbucket repo with root LICENSE | **DONE** | https://github.com/jackhu24-ship-it/phantom-grid-skyscout (root `LICENSE` MIT + GRID data terms; `.gitignore` excludes raw data, caches and secrets) |
| 3 | Demo Video - public YouTube, 3 minutes or less | **DONE** | https://youtu.be/rwZr7ELeLiQ (`05_DemoVideo_1440P/skyscout_demo_1440p.mp4`, 2560x1440, 30 fps, 161.433 s, H.264/AAC, 27,566,591 B) |
| 4 | Methodology Write-up | **READY for paste** | `07_SubmissionPackage/METHODOLOGY_WRITEUP.md` |
| 5 | Tooling Explanation - use at least one JetBrains tool and explain it | **DONE (factual evidence)** | JetBrains account login, promo-code redemption, Toolbox 3.10.2.0, PyCharm 2026.3.2, Junie plugin installed, `.idea` project config created, tests run (13/13 OK). See `07_SubmissionPackage/TOOLING_EXPLANATION.md` and `07_SubmissionPackage/jetbrains_evidence/`. |
| 6 | Devpost project fields (name, tagline, inspiration, what it does, how we built it, challenges, accomplishments, what we learned, what's next, Built With, links) | **READY for paste** | `07_SubmissionPackage/DEVPOST_FIELDS.md`; replace all `[PENDING]` placeholders first |
| 7 | Bonus: AI-Powered Workflow Story ($1,000) | **DRAFT READY - eligibility at risk** | `07_SubmissionPackage/AI_SHOWCASE.md` documents the real OpenCode AI-agent workflow. It is included as supporting material; confirmation that it qualifies without JetBrains AI usage is for the organizer/commander |

---

## 2. JetBrains tooling blocker (mandatory)

- [x] Sign in to the JetBrains account that received the promo emails (account: `jackhu24@gmail.com`; login confirmed).
- [x] Redeem the **All Products Pack** code, then **AI Ultimate** (AI Ultimate requires an existing entitlement; All Products Pack satisfies that order). Redeemed on https://www.jetbrains.com/store/redeem/ (personal data: Jack Hu / jackhu24@gmail.com / Taiwan).
- [x] Install a JetBrains IDE (PyCharm 2026.3.2 via winget) and Junie plugin (`org.jetbrains.junie` installed via PyCharm CLI).
- [x] PyCharm project config created for `02_SourceCode/` (`.idea/` present); `.junie/guidelines.md` present.
- [x] Performed real tooling actions and captured evidence: PyCharm/Junie install, `.idea` project config, test run (13/13 OK) recorded in `07_SubmissionPackage/jetbrains_evidence/` (no fabricated screenshots/transcripts).
- [ ] Save real artifacts (e.g. sanitized `.idea/` metadata, transcript/screenshots) with no promo codes, account tokens or machine secrets.
- [x] Rewrote `07_SubmissionPackage/TOOLING_EXPLANATION.md` and updated `README.md`, `match_manifest.yaml` and Devpost fields to reflect completed factual status.
- [ ] Paste the factual Tooling Explanation into the Devpost field.

Promo codes are stored only in the external temp note `C:\Users\user\AppData\Local\Temp\opencode\cloud9_jetbrains_codes_DO_NOT_COMMIT.txt` and must never enter the repository, docs or archive. `scripts/static_audit.py` and `scripts/zip_audit.py` scan for them.

---

## 3. Public links to replace before submission

| Placeholder | Where | Replace with |
| :--- | :--- | :--- |
| `[PENDING: public GitHub repository]` | `07_SubmissionPackage/DEVPOST_FIELDS.md`, `README.md`, `match_manifest.yaml` (`public_repo`) | **DONE** - https://github.com/jackhu24-ship-it/phantom-grid-skyscout |
| `[PENDING: public YouTube upload ...]` | `07_SubmissionPackage/DEVPOST_FIELDS.md`, `README.md`, `match_manifest.yaml` (`youtube_url`) | **DONE** - https://youtu.be/rwZr7ELeLiQ |
| Tooling Explanation text | `07_SubmissionPackage/TOOLING_EXPLANATION.md`, `README.md`, `DEVPOST_FIELDS.md` | Completed (factual): Toolbox/PyCharm/Junie installed, promo codes redeemed, `.idea` created, tests run |

After replacing links, re-run the static audit and rebuild the release archive if the repository content changes.

---

## 4. Final submission steps (Antigravity / commander)

1. **Independent verification:** re-run the pipeline and confirm the bundle SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`; run the 13 unit tests; run `scripts/static_audit.py` and `scripts/zip_audit.py`; inspect the dashboard, 9-page PDF and 161.433 s video.
2. **JetBrains evidence:** complete section 2 above.
3. **Publish repository:** create a PUBLIC GitHub repository containing this package (root `LICENSE`, `.junie/guidelines.md`, no raw data, no promo codes, no blobs over 100 MB); verify the pushed tree matches `08_AuditReceipts/SHA256SUMS.txt`.
4. **Publish video:** upload `05_DemoVideo_1440P/skyscout_demo_1440p.mp4` to YouTube as public/unlisted-accessible (<= 3 minutes); verify playback and audio.
5. **Fill Devpost:** paste fields from `07_SubmissionPackage/DEVPOST_FIELDS.md`, replace all placeholders, add the public repo and YouTube links, and choose Category 1 (VAL/GC).
6. **Submit before deadline:** 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei. Keep the confirmation receipt.
7. **After official confirmation:** move the event folder from the mirror sandbox to the G: drive event area and update `TOURNAMENT_INVENTORY_20261221.md`.

---

## 5. Evidence index

| Evidence | Location |
| :--- | :--- |
| Aggregate bundle (4,861,670 B) | `02_SourceCode/web/data/aggregate.json` and `aggregate.js` |
| Pipeline run receipt (runtime 324.77 s, QA 7/7) | `08_AuditReceipts/pipeline_run.json` |
| Per-series audit (82 rows) | `08_AuditReceipts/series_audit.json` |
| Summary statistics | `08_AuditReceipts/summary_stats.json` |
| Static check log | `08_AuditReceipts/static_checks.log` |
| Release payload SHA-256 sums | `08_AuditReceipts/SHA256SUMS.txt` |
| Robustness and boundary audit | `09_ChaosReports/DATA_AND_ROBUSTNESS_AUDIT.md` |
| Release archive and notes | `10_Releases/skyscout_v0.1.0.zip`, `10_Releases/RELEASE_NOTES.md` |
| Demo video metadata and narration summary | `05_DemoVideo_1440P/DEMO_VIDEO_NOTES.md` |
| Slide deck notes | `04_Slides_PDF/SLIDES_NOTES.md` |
| Live app guide and screenshots | `06_LiveApp/LIVE_APP.md`, `06_LiveApp/shot_*.png` |
