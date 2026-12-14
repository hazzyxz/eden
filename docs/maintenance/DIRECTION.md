# Maintenance and Evolution Direction: Code Rot Cleanup

**Course:** WIF3005 Software Maintenance and Evolution (S1 2026/2027)  
**Repository:** `hazzyxz/eden` (forked from `sahana/eden`)  
**Baseline:** Commit `44bfc3cf0` (Sahana Eden v6.2), tagged as `baseline-v6.2`  
**Integration Branch:** `maintenance` (do not commit directly to `master`)

---

## 1. Chosen Direction and Why It Matters

Following our Tutorial 5 audit and group poll, our team selected **Code Rot** as our single maintenance and evolution direction through Week 13.

Sahana Eden sits in **Quadrant 4 (Low Technical Quality, High Business Value)** of the legacy portfolio chart. Years of patches and partial refactors have left behind:

- Dead external service integrations (`modules/gcm.py` — 566 lines; `modules/tropo.py` — 663 lines) still wired into controllers, messaging handlers, models, background tasks, and 19 language files.
- A pasted third-party library (`modules/pyparsing.py`, version 2.4.1, 6,694 lines) instead of a managed package in `requirements.txt`.
- 1,540 `TODO` / `@ToDo` / `FIXME` comments scattered across Python files (heaviest in `s3db/gis.py`, `s3db/req.py`, and `s3db/hrm.py`).
- An incomplete rename leaving ~158 classes using the legacy `S3` prefix alongside newer naming styles.
- Oversized files such as `hrm.py` (10,814 lines), `dvr.py` (10,665 lines), and `pr.py` (9,715 lines).

Cleaning up code rot matters most because any future upgrade, documentation effort, or architectural improvement has to work through this clutter first. It is also measurable and realistic to complete safely within our project timeline.

---

## 2. Maintenance Type (ISO/IEC 14764)

- **Preventive Maintenance (Primary):** Remove dead code, resolve naming inconsistencies, triage hidden technical debt, and add automated CI checks to improve maintainability before rot causes harder failures.
- **Adaptive Maintenance (Secondary):** Remove integrations for externally shut-down services (Google Cloud Messaging and Tropo) and move `pyparsing` to a managed dependency in `requirements.txt`.

---

## 3. Evolution Strategy Assessment

We evaluated the six legacy system options from Chapter 4 before selecting our approach:

| Option Considered                        | Verdict      | Reason                                                                                                               |
| :--------------------------------------- | :----------- | :------------------------------------------------------------------------------------------------------------------- |
| **Freeze**                               | Rejected     | Leaves dead services, unpatched bundled libraries, and 1,540 TODOs unresolved.                                       |
| **Outsource**                            | Rejected     | Not applicable for an open-source student maintenance project.                                                       |
| **Discard & Redevelop**                  | Rejected     | Sahana Eden has 15,000+ commits; rewriting from scratch ("Cold Turkey") is high-risk and infeasible in one semester. |
| **Wrap**                                 | Rejected     | Adding a wrapper hides legacy complexity behind an interface but does not fix internal code rot.                     |
| **Migrate**                              | Rejected     | Full platform migration (e.g., moving off web2py) typically spans years and carries severe disruption risk.          |
| **Carry on Maintenance + Reengineering** | **Selected** | Lets us clean up technical debt directly inside the working codebase with low risk and measurable results.           |

### Reengineering Framework

- **Strategy:** **Rework** at the implementation level (re-coding through refactoring and renovation in place).
- **Approach:** **Iterative** — cleaning a small set of components at a time via isolated branches and Pull Requests so the application remains runnable throughout.
- **Process Model:** **Byrne & Gustafson's Phase Reengineering Model** (_Analysis & Planning → Renovation → Target System Testing → Redocumentation → Acceptance & System Transition_).

---

## 4. Target End Goal and Scope Guardrails

By our code freeze on **24 December 2026**, our team aims to deliver:

1. **~7,900 lines of dead or bundled code removed** (`gcm.py`, `tropo.py`, and `pyparsing.py`) with the running application verified before and after.
2. **`pyparsing` managed cleanly via `requirements.txt`**, verified against calendar and `$filter` query paths.
3. **1,540 TODO/FIXME comments inventoried**, with the top three files (`gis.py`, `req.py`, `hrm.py`) tracked as labeled GitHub Issues and a small batch of trivial items fixed.
4. **A low-risk batch of legacy `S3` classes renamed** (`S3Audit`, `S3MasterKey`, `S3Msg`, `S3Sync`) with zero broken references.
5. **Automated CI checks via GitHub Actions** (`compileall`, `pyflakes`, and unit tests where supported) passing on every PR.
6. **Reproducible before-and-after metrics** (`baseline.json` vs. `after.json`) using identical counting commands.

**Explicitly Out of Scope (Stretch Only):** Splitting monolithic model files like `s3db/hrm.py` (10,814 lines). Because web2py dynamically loads `s3db` models by filename, splitting it within two weeks carries high regression risk.

---

## 5. Team Task Division and Branch Structure

Every member branches from `baseline-v6.2`, commits from their own GitHub account, and opens a Pull Request into `maintenance`.

| Member                                 | Branch Name                  | Technical Deliverable (PR)                                                             | Video & Report Role                                                                                                      |
| :------------------------------------- | :--------------------------- | :------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------- |
| **Sya** _(Leader)_                     | `docs/maintenance-plan`      | `DIRECTION.md`, PR template, PR reviews/merges, SP3 lead                               | Storyline oversight, Scene 3 (Decision), Report ZIP assembly                                                             |
| **Muadz** _(Video Lead)_               | `cleanup/todo-triage`        | TODO script, GitHub Issues for top 3 files, small TODO fixes, README/doc updates       | Video Story Director: 1-page storyboard, direct filming, YouTube Public upload & Spectrum link, Report evaluation tables |
| **Izzani** _(Baseline & Video Editor)_ | `chore/baseline-metrics`     | `baseline-v6.2` tag & Release, `baseline.json` script, unit-test check, Before footage | Video Editor & Co-Lead: edit video (8–9 min), captions, Before/After overlays & 8-member credits                         |
| **Mel**                                | `cleanup/unbundle-pyparsing` | Remove `modules/pyparsing.py`, add to `requirements.txt`, test calendar & `$filter`    | Team AI Usage Log (Report Section 7) & output verification                                                               |
| **Syuk**                               | `ci/github-actions`          | GitHub Actions CI workflow (`compileall`, `pyflakes`, tests) & Docker setup docs       | Record CI green-check scene & Report Section 5 tool setup screenshots                                                    |
| **Hafiz**                              | `cleanup/remove-tropo`       | Impact analysis + remove `tropo.py` and messaging hooks _(merges first)_               | Co-record Before/After messaging clips & Scene 5 (Challenges)                                                            |
| **Hazim**                              | `cleanup/remove-gcm`         | Impact analysis + remove `gcm.py` and task/channel hooks _(rebases after Hafiz)_       | Co-record Before/After messaging clips & Report Section 8 (Challenges)                                                   |
| **Pia**                                | `refactor/rename-s3-classes` | Impact analysis + rename `S3Audit`, `S3MasterKey`, `S3Msg`, `S3Sync`                   | Record Before/After code walkthrough & compile Report Appendices A–D                                                     |

---

## 6. Workflow Rules and Schedule

### Repository Rules

- **Base commit:** Always branch off `baseline-v6.2` (`44bfc3cf0`).
- **Branch naming:** Use `<type>/<short-task>` (e.g., `cleanup/remove-tropo`, `ci/github-actions`).
- **Pull Requests:** Target `maintenance` (never `master`), include a brief Impact Analysis (SIS, CIS, ripple levels), and request review from the team leader.
- **Merge order for messaging:** `cleanup/remove-tropo` merges first; `cleanup/remove-gcm` rebases onto `maintenance` before merging.
- **Ignored runtime files:** Never commit `databases/` or `sessions/`.
- **AI usage tracking:** If you use an AI tool to analyze code, draft tests, or review changes, log the tool, prompt purpose, and how you verified the output in the PR template so Mel can consolidate Report Section 7.

### Milestones

- **13–14 Dec 2026:** Baseline tag, metrics script, Before footage, direction doc, and branches created.
- **15–17 Dec 2026 (Week 10):** Impact analyses + early draft PRs (`pyparsing`, `CI`, `TODO inventory`) + **Show Progress 3 (5%)**.
- **18–23 Dec 2026 (Week 11):** Core cleanup PRs reviewed and merged into `maintenance` (contributors check on 20 Dec).
- **24–25 Dec 2026:** Code freeze, `after.json` metrics rerun, and After app recording.
- **26 Dec 2026 – 1 Jan 2027 (Week 12):** Film, edit (≤10 min), upload **Story Video (10%)** as Public on YouTube, and post link to Spectrum.
- **2–8 Jan 2027 (Week 13):** Finalize and submit **Group Project Report (15%)** `.zip` and repo link before **8 Jan 2027, 11:59 PM**.
