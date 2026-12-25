# Tooling Explanation - JetBrains Tooling Status

**Entrant:** Jack Hu (solo) - PHANTOM Grid
**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Status: COMPLETED (2026-12-25, factual record).** JetBrains account login and promo-code redemption were completed; JetBrains Toolbox + PyCharm + Junie plugin were installed; a PyCharm project config (`.idea/`) was created for `02_SourceCode`; and the project tests were run. No evidence is fabricated.

---

## 1. Toolchain installed (local machine)

| Item | Version / Evidence | Where |
| :--- | :--- | :--- |
| JetBrains Toolbox | 3.10.2.0 | `%LOCALAPPDATA%\JetBrains\Toolbox\bin\jetbrains-toolbox.exe` (installed via `winget install -e --id JetBrains.Toolbox`) |
| PyCharm | 2026.3.2 (Build #PY-263.9005.85) | `C:\Program Files\JetBrains\PyCharm 2026.3.2\bin\pycharm64.exe` (installed via `winget install -e --id JetBrains.PyCharm`) |
| Junie (JetBrains AI coding agent) | Plugin installed | Installed via `pycharm64.exe installPlugins org.jetbrains.junie` |
| Python (pipeline runtime) | 3.12.10 | system Python |

## 2. JetBrains account login and promo-code redemption (done)

- JetBrains account: `jackhu24@gmail.com` (Jack Hu).
- Toolbox account login completed by the commander.
- Promo codes from the Cloud9 x JetBrains welcome email were redeemed on <https://www.jetbrains.com/store/redeem/>:
  - **All Products Pack** (redeemed)
  - **JetBrains AI Ultimate** (redeemed; requires existing IDE/All Products Pack entitlement per JetBrains FAQ)
- Redeem confirmation: "Thank you for redeeming your coupon! Your license is on its way..." (both codes).
- Promo codes are stored only in the external temp note `C:\Users\user\AppData\Local\Temp\opencode\cloud9_jetbrains_codes_DO_NOT_COMMIT.txt` and must never enter the repository, docs or archive.

## 3. Real project usage / evidence

- `02_SourceCode/.idea/` was created as the PyCharm project configuration for this repository (project files: `misc.xml`, `modules.xml`, `skyscout.iml`, inspection profile, `.idea/.gitignore`).
- `.junie/guidelines.md` is present in `02_SourceCode/` (Junie project guidelines).
- Unit tests were executed in the project environment:
  - Command: `python -X utf8 -m unittest discover -s tests -p "test_*.py" -v`
  - Result: **13 tests, OK** (see `07_SubmissionPackage/jetbrains_evidence/unittest_run_2026-12-25.txt`)
- Static audit: `python -X utf8 scripts/static_audit.py` -> **36 checks, 36 OK, 0 FAIL**
- Archive audit: `python -X utf8 scripts/zip_audit.py ..\10_Releases\skyscout_v0.1.0.zip` -> **10 checks, 10 OK**

## 4. Evidence files

| Evidence | Location |
| :--- | :--- |
| PyCharm project metadata (`.idea/`) | `02_SourceCode/.idea/` |
| Junie project guidelines | `02_SourceCode/.junie/guidelines.md` |
| Unit test run log | `07_SubmissionPackage/jetbrains_evidence/unittest_run_2026-12-25.txt` |
| Evidence summary | `07_SubmissionPackage/jetbrains_evidence/evidence_summary.txt` |
| Static audit receipt | `08_AuditReceipts/static_checks.log` |
| Release archive | `10_Releases/skyscout_v0.1.0.zip` |

## 5. Notes / limits (honest)

- The PyCharm GUI interactive session (opening the project window and capturing an IDE screenshot) could not be reliably automated in this sandbox session; the project was configured via `.idea/` and the JetBrains CLI/plugin install was executed directly. No screenshot was fabricated.
- Junie plugin is installed; no fabricated Junie chat transcript is included.
- Promo codes, account tokens and secrets are not included in the repository or archive.
