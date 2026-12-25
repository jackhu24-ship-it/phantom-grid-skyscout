# SkyScout v0.1.0 Release Notes

**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 (Category 1: VAL/GC)
**Entrant:** Jack Hu (solo, PHANToM Grid)
**Version:** 0.1.0
**Status:** built in the mirror sandbox; independent verification completed by Antigravity on 2026-12-25 (13/13 unit tests, 36/36 static checks, 10/10 archive checks) and published to GitHub PUBLIC and YouTube. **Remaining before Devpost submission:** JetBrains tooling evidence and final Devpost submission (Q46 OPEN).

> Archive measurements below were recorded after `scripts/build_release.py` and `scripts/zip_audit.py` ran. The archive itself is not placed inside the archive.

## 1. Release archive

| Item | Value |
| :--- | :--- |
| Archive | `10_Releases/skyscout_v0.1.0.zip` |
| Top-level folder | `skyscout_v0.1.0/` |
| Entries | 60 |
| Archive size | 30,242,088 B |
| Archive SHA-256 | `defa2b537e908e787d729ab8ae13e0fb607d52efd72b831aaa3f0cb13b953fe5` |
| `testzip()` | `None` (clean) |
| `zip_audit.py` | 10/10 checks OK (maker-side archive audit re-run 2026-12-25; independent verification recorded in `handoff01.md` Q46) |
| `SHA256SUMS.txt` | 59 payload entries (matches archive entries) |
| Build command | `cd 02_SourceCode; python -X utf8 scripts/build_release.py` |
| Audit command | `cd 02_SourceCode; python -X utf8 scripts/zip_audit.py ..\10_Releases\skyscout_v0.1.0.zip` |

## 2. Payload

The archive carries the public submission payload: root docs (`README.md`, `match_manifest.yaml`, `LICENSE`, `.gitignore`) plus drawers `01_Specs` through `09_ChaosReports`, including audit receipts (`pipeline_run.json`, `series_audit.json`, `summary_stats.json`, `static_checks.log`, `SHA256SUMS.txt`).

Excluded from the archive and from `SHA256SUMS.txt`:

- `10_Releases/` (including this archive and these notes; matches the NTL release convention)
- `__pycache__/`, `*.pyc`, `.git/`, editor and OS caches
- raw GRID data (`.zst`, `.zstd`, `.jsonl`, `.parquet`, `.feather`, `.sqlite*`, `.duckdb`, `.db`), local dataset mirrors and archives
- JetBrains promo codes and secret-like files (`.env*`, `*.key`, `*.pem`, `*cloud9_jetbrains_codes*`)

## 3. Provided hashes

- `08_AuditReceipts/SHA256SUMS.txt` lists SHA-256 and relative path for every payload file except itself; `scripts/zip_audit.py` confirms it matches the archive entries.
- Aggregate bundle: `02_SourceCode/web/data/aggregate.json`, 4,861,670 B, SHA-256 `ac443fdbe22bcebe070717a577746f5a75082b2ff9f87a5ab176a1e7859d1ad6`.
- Demo video: `05_DemoVideo_1440P/skyscout_demo_1440p.mp4`, 27,566,591 B, SHA-256 `6511f89f1e8d6fe0d081b7f9480816dd5db7097890277ed8fe2a3853e97ee65a`.
- Slide deck: `04_Slides_PDF/slides.pdf`, 1,202,060 B, SHA-256 `55b5b02c415b1fc6f1069a4824fa46604ed23b36aabd3f5a350a97911dc7c875`.

## 4. Remaining before Devpost submission

- Antigravity independent verification: **DONE** (recorded 2026-12-25 in `handoff01.md` Q46) - 13/13 unit tests, 36/36 static checks, 10/10 archive checks, ffprobe metadata (161.43 s) and visual review of cover, 9-page PDF and screenshots.
- Public GitHub repository: **DONE** - https://github.com/jackhu24-ship-it/phantom-grid-skyscout (main, commit `1a2a934`; 62 files at initial publication, including this release archive and this notes file).
- Public YouTube demo upload: **DONE** - https://youtu.be/rwZr7ELeLiQ (161.433 s, under 3 minutes).
- JetBrains tooling evidence: **PENDING (mandatory blocker)** - account login, promo-code redemption, IDE/Junie installation and real usage are **not yet performed**; see `07_SubmissionPackage/TOOLING_EXPLANATION.md`.
- Devpost submission: **PENDING** - deadline 2027-01-13 03:00 Taipei.
- Post-submission: move the event folder to the G: drive event area after official confirmation.

See the root `README.md` for architecture, four diagrams + Table 1, evidence and the full landing list.
