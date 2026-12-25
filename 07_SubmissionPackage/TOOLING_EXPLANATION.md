# Tooling Explanation - JetBrains Tooling Status

**Entrant:** Jack Hu (solo) - PHANToM Grid
**Event:** Cloud9 x JetBrains: Sky's The Limit Hackathon 2026
**Status: PENDING - JetBrains tools have NOT been used yet in this build.**

> This document is deliberately explicit because the hackathon's Devpost rules require entrants to use at least one JetBrains tool (IDE, Junie or Air) and explain that use in the submission. The current mirror-sandbox build does **not** satisfy that evidence requirement. It must be completed under the commander's JetBrains account before submission.

---

## 1. What the rules require

From `01_Specs/COMPETITION_NOTES.md`:

- Use at least one JetBrains tool and explain how it was used in the **Tooling Explanation** field.
- Encouraged repository evidence: `.idea`, `.junie` or `.air` artifacts from real use.
- Promo codes received for the event: **All Products Pack** (2 months) and **AI Ultimate** (2 months). Codes are stored outside the repository at `C:\Users\user\AppData\Local\Temp\opencode\cloud9_jetbrains_codes_DO_NOT_COMMIT.txt` and must never be committed.
- AI Ultimate requires an existing IDE, All Products Pack, trial or EAP entitlement; a student licence does not qualify.

## 2. What is actually present on the build machine

| Check | Result |
| :--- | :--- |
| JetBrains IDE executables (`pycharm64.exe`, `idea64.exe`, `webstorm64.exe`, `junie.exe`, `air.exe`, `toolbox.exe`) | Not found in common locations or on PATH |
| JetBrains account login | Not performed in the mirror sandbox |
| Promo-code redemption | Not performed; requires the commander's account login |
| Real `.idea` / `.air` artifacts from IDE use | Not present |
| `.junie/guidelines.md` project guidelines | Present in `02_SourceCode/.junie/guidelines.md` as repository configuration only; this is **not** evidence that Junie was run |
| JetBrains AI credits / AI Ultimate activated | No |
| OpenCode AI coding agent used to build the package | Yes - see `AI_SHOWCASE.md`; this is not a JetBrains product |

SkyScout and all of its files were produced by an OpenCode AI agent inside the mirror sandbox, using Python 3.12, Pillow, ffmpeg, Windows SAPI and headless Chrome. No JetBrains tool was used, and this document does not claim otherwise.

## 3. How this gap is handled

1. **No fabricated evidence.** The package does not contain fake `.idea` files, screenshots of IDEs that were not run, or claims of Junie/AI assistance.
2. **Pending marker everywhere.** The README, competition notes, landing checklist and submission checklist all flag the tooling item as pending.
3. **Symmetry with the project.** `02_SourceCode/.junie/guidelines.md` already encodes the project conventions an IDE agent would need: commands, data rules, fail-closed QA, no raw rows, no secrets, English-only public docs and no formal PASS claims. It is safe to keep and useful once Junie is activated, but it is labelled as configuration, not usage evidence.
4. **Submission gate.** The project should not be submitted on Devpost until the tooling evidence below is completed and reviewed, or until the commander explicitly accepts the eligibility risk.

## 4. Completion runbook (commander / Antigravity)

Do these steps outside the repository, never on the G: drive build path, and never commit codes or account data:

1. Sign in to the JetBrains account that received the promo emails.
2. Redeem the All Products Pack code, then redeem AI Ultimate (AI Ultimate requires an existing entitlement; All Products Pack satisfies that order).
3. Install a JetBrains IDE on the local machine (PyCharm is the natural fit for the Python pipeline; WebStorm fits the static JS dashboard). Install Junie / the JetBrains AI plugin if the account entitlement provides them.
4. Open `02_SourceCode/` as the project so `.junie/guidelines.md` is picked up.
5. Run one or more real actions and capture verifiable evidence:
   - use the IDE to run `python -X utf8 -m unittest discover -s tests -v` and the pipeline or a small smoke run;
   - use Junie on a real, small task (for example a code review note or a documentation lint) and keep the resulting conversation/commit;
   - if AI Ultimate credits are used, record the actual action, date/time and outcome.
6. Save real artifacts (for example `.idea/` project metadata that contains no secrets or local absolute tokens, and Junie transcript screenshots or exported logs) in the expected location without including promo codes, account email tokens or machine secrets.
7. Replace this file's pending status with a factual account: which JetBrains tool, which version, which task, what changed as a result, and where the evidence lives. Add the evidence to `07_SubmissionPackage/SUBMISSION_CHECKLIST.md` and paste the final wording into the Devpost **Tooling Explanation** field.
8. Re-run the static audit and rebuild the release archive.

## 5. What the Tooling Explanation field should look like once completed

Use four short paragraphs:

1. **Tool and version** - e.g. "WebStorm 2026.x with Junie" or "PyCharm 2026.x with JetBrains AI Assistant".
2. **Task performed** - what you asked it to do inside SkyScout, with a link or screenshot of the real run.
3. **Files or checks affected** - which files the tool touched or reviewed and how you verified the change.
4. **Outcome** - what improved, what was rejected, and confirmation that no raw GRID data or promo codes entered the tooling session or repository.

Until those four paragraphs are backed by real evidence, this field remains **PENDING**.
