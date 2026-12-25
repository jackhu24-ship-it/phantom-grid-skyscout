# Devpost Submission Checklist - SkyScout

**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Entrant:** Jack Hu (solo, PHANToM Grid) - Devpost registration completed 2026-12-22
**Category:** Category 1 (VAL/GC) - Utility Placement & Ability Analysis Engine + Operator Tendency & Sniper Profiler
**Deadline:** 2027-01-12 11:00 AM PT = 2027-01-13 03:00 Taipei
**Status:** package built in the mirror sandbox; **not submitted**. One blocker remains open: JetBrains tooling usage evidence (YouTube uploaded: https://youtu.be/rwZr7ELeLiQ; GitHub PUBLIC: https://github.com/jackhu24-ship-it/phantom-grid-skyscout).

> Do not press **Submit** on Devpost while any mandatory item below is unchecked. Mandatory fields marked BLOCKER can make the entry ineligible if skipped.

---

## 1. Mandatory Devpost requirements

| # | Requirement | Status | Evidence / next action |
| :-: | :--- | :--- | :--- |
| 1 | Working Project | **READY for verification** | Offline dashboard in `02_SourceCode/web/` (5 tabs); pipeline in `02_SourceCode/skyscout/`; screenshots in `06_LiveApp/`; guide in `06_LiveApp/LIVE_APP.md` |
| 2 | Code Repository - public GitHub/GitLab/Bitbucket repo with root LICENSE | **DONE** | https://github.com/jackhu24-ship-it/phantom-grid-skyscout (root `LICENSE` MIT + GRID data terms; `.gitignore` excludes raw data, caches and secrets) |
| 3 | Demo Video - public YouTube, 3 minutes or less | **DONE** | https://youtu.be/rwZr7ELeLiQ (`05_DemoVideo_1440P/skyscout_demo_1440p.mp4`, 2560x1440, 30 fps, 161.433 s, H.264/AAC, 27,566,591 B) |
| 4 | Methodology Write-up | **READY for paste** | `07_SubmissionPackage/METHODOLOGY_WRITEUP.md` |
| 5 | Tooling Explanation - use at least one JetBrains tool and explain it | **BLOCKER - PENDING** | JetBrains account login, promo-code redemption, IDE/Junie installation and real tool use have **not** happened. See `07_SubmissionPackage/TOOLING_EXPLANATION.md` for the completion runbook. Do not claim JetBrains usage until backed by real evidence |
| 6 | Devpost project fields (name, tagline, inspiration, what it does, how we built it, challenges, accomplishments, what we learned, what's next, Built With, links) | **READY for paste** | `07_SubmissionPackage/DEVPOST_FIELDS.md`; replace all `[PENDING]` placeholders first |
| 7 | Bonus: AI-Powered Workflow Story ($1,000) | **DRAFT READY - eligibility at risk** | `07_SubmissionPackage/AI_SHOWCASE.md` documents the real OpenCode AI-agent workflow. It is included as supporting material; confirmation that it qualifies without JetBrains AI usage is for the organizer/commander |

---

## 2. JetBrains tooling blocker (mandatory)

- [ ] Sign in to the JetBrains account that received the promo emails.
- [ ] Redeem the **All Products Pack** code, then **AI Ultimate** (AI Ultimate requires an existing entitlement; All Products Pack satisfies that order).
- [ ] Install a JetBrains IDE (PyCharm for the Python pipeline, WebStorm for the static JS dashboard) and Junie or the JetBrains AI plugin if entitled.
- [ ] Open `02_SourceCode/` as the project so `.junie/guidelines.md` is loaded.
- [ ] Perform real work and capture evidence: run the test suite or pipeline inside the IDE, run one real Junie/AI task, record what changed.
- [ ] Save real artifacts (e.g. sanitized `.idea/` metadata, transcript/screenshots) with no promo codes, account tokens or machine secrets.
- [ ] Rewrite `07_SubmissionPackage/TOOLING_EXPLANATION.md` and update `README.md`, `match_manifest.yaml` and `02_SourceCode/README.md` to remove the pending label.
- [ ] Paste the factual Tooling Explanation into the Devpost field.

Promo codes are stored only in the external temp note `C:\Users\user\AppData\Local\Temp\opencode\cloud9_jetbrains_codes_DO_NOT_COMMIT.txt` and must never enter the repository, docs or archive. `scripts/static_audit.py` and `scripts/zip_audit.py` scan for them.

---

## 3. Public links to replace before submission

| Placeholder | Where | Replace with |
| :--- | :--- | :--- |
| `[PENDING: public GitHub repository]` | `07_SubmissionPackage/DEVPOST_FIELDS.md`, `README.md`, `match_manifest.yaml` (`public_repo`) | **DONE** - https://github.com/jackhu24-ship-it/phantom-grid-skyscout |
| `[PENDING: public YouTube upload ...]` | `07_SubmissionPackage/DEVPOST_FIELDS.md`, `README.md`, `match_manifest.yaml` (`youtube_url`) | **DONE** - https://youtu.be/rwZr7ELeLiQ |
| Tooling Explanation pending text | `07_SubmissionPackage/TOOLING_EXPLANATION.md`, `README.md`, `DEVPOST_FIELDS.md` | Verified JetBrains tool, version, task, files and outcome |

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
