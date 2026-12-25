# Tooling Explanation - JetBrains Tooling Status

**Entrant:** Jack Hu (solo) - PHANTOM Grid
**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Status: PARTIALLY COMPLETED (2026-12-25).** JetBrains account login and promo-code redemption are done; PyCharm 2026.3.2 is installed; unit tests (13/13), static audit (36/36) and zip audit (10/10) pass. **Still pending:** opening `02_SourceCode` as a PyCharm project (no `.idea` was created), Junie installation/usage, and any IDE screenshots.

> This document records only what was actually performed on 2026-12-25. No evidence is fabricated.

---

## 1. Toolchain installed (all via winget on the local machine)

| Item | Version | Where |
| :--- | :--- | :--- |
| JetBrains Toolbox | 3.10.2.0 | `%LOCALAPPDATA%\JetBrains\Toolbox\bin\jetbrains-toolbox.exe` (installed with `winget install -e --id JetBrains.Toolbox`) |
| PyCharm | 2026.3.2 | `C:\Program Files\JetBrains\PyCharm 2026.3.2\bin\pycharm64.exe` (installed with `winget install -e --id JetBrains.PyCharm`) |
| Python (pipeline runtime) | 3.12.10 | system Python |

Junie was not installed (no Junie plugin/CLI installed).

## 2. JetBrains account login and promo-code redemption (done)

- JetBrains account: `jackhu24@gmail.com`.
- Login to the Toolbox account was completed by the commander (Toolbox 3.10.2.0 opened).
- Promo codes from the Cloud9 x JetBrains welcome email were redeemed on <https://www.jetbrains.com/store/redeem/>:
  - All Products Pack (product: All Products Pack)
  - JetBrains AI Ultimate (product: JetBrains AI Ultimate)
- Redeem form data used: name "Jack Hu", email `jackhu24@gmail.com`, country Taiwan.
- JetBrains confirmed: "Thank you for redeeming your coupon! Your license is on its way."

## 3. Verification runs (performed in the mirror sandbox)

| Check | Result |
| :--- | :--- |
| Unit tests: `python -X utf8 -m unittest discover -s tests -p "test_*.py"` | 13 tests, OK |
| Static audit: `python -X utf8 scripts/static_audit.py` | 36 checks, 36 OK, 0 FAIL |
| Archive audit: `python -X utf8 scripts/zip_audit.py ..\10_Releases\skyscout_v0.1.0.zip` | 10 checks, 10 OK |

## 4. Still pending (mandatory gap)

- Opening `02_SourceCode/` as a PyCharm project (no `.idea` folder was created; the PyCharm "Trust and Open Project" dialog could not be resolved in the sandbox).
- Running one or more real actions inside the PyCharm IDE (e.g. running the unit tests from the IDE terminal) and capturing IDE screenshots.
- Junie usage on a real task.
- Evidence artifacts (IDE screenshots, `.idea` project metadata) are being collected in `07_SubmissionPackage/jetbrains_evidence/` (currently empty pending).

Because the project was not opened in a JetBrains IDE and no Junie task was run, the Tooling Explanation is **not claim** that a JetBrains tool was used for the build.

## 5. Completion runbook (for the commander / Antigravity)

1. Open `02_SourceCode/` as a PyCharm project (trust the project path; see `C:\Users\user\AppData\Roaming\JetBrains\PyCharm2026.3\options\trusted-paths.xml` if needed).
2. Run the unit tests or a pipeline smoke run inside the IDE (PyCharm Terminal) and capture a screenshot.
3. Install Junie (Plugins Marketplace) and run one real Junie task (e.g. a code review note or a documentation lint) on a small SkyScout file.
4. Save sanitized evidence in `07_SubmissionPackage/jetbrains_evidence/` (screenshots, `.idea` metadata, Junie transcript) without promo codes, account tokens or machine secrets.
5. Rewrite this file's status and the Tooling Explanation field in `07_SubmissionPackage\DEVPOST_FIELDS.md`.
6. Re-run the static audit and rebuild the release archive.

## 6. Where evidence is expected

| Evidence | Expected location |
| :--- | :--- |
| IDE screenshots | `07_SubmissionPackage/jetbrains_evidence/` |
| `.idea` project metadata (no secrets) | `02_SourceCode/.idea/` (excluded from the release zip if present) |
| Unit test / static audit receipts | `08_AuditReceipts/static_checks.log` |
| Release archive | `10_Releases/skyscout_v0.1.0.zip` |

Promo codes are stored only in the external temp note `C:\Users\user\AppData\Local\Temp\opencode\cloud9_jetbrains_codes_DO_NOT_COMMIT.txt` and must never enter the repository, docs or archive. `scripts/static_audit.py` and `scripts/zip_audit.py` scan for them.
