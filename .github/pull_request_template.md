## Summary

**Related Issue / Stream:** #
**Owner:** @

## Maintenance Type (ISO/IEC 14764)

- [ ] Preventive (cleaning up rot, dead code, naming, CI, or technical debt)
- [ ] Adaptive (removing dead external services or updating dependency management)
- [ ] Corrective (fixing a bug found during cleanup)
- [ ] Perfective / Redocumentation (improving docs, metrics, or readability)

---

## Short Impact Analysis (Complete Before Coding)

- **Starting Impact Set (SIS — direct files modified):**
  - `path/to/file.py`
- **Candidate Impact Set (CIS — dependent files & ripple levels):**
  - Level 1: `path/to/dependent.py` (reason: call / data / co-change)
  - Level 2: `path/to/indirect.py` (if any)
- **How dependencies were checked:** (e.g., `git grep -w`, VS Code Find All References, `git log`)
- **Main risk & how it was handled:**

---

## Verification & Before/After Evidence

- [ ] Verified locally on the running app (describe pages/flows checked below)
- [ ] `compileall` / syntax check passed
- [ ] `pyflakes` / CI checks passed (or noted if CI not yet merged)

**Test notes / output:**

- ***

## AI Usage Disclosure (For Report Section 7)

- [ ] No AI tools were used for this PR
- [ ] AI tool(s) used:
  - **What AI helped with:**
  - **How I verified the output manually:**

---

## Pre-Merge Checklist

- [ ] Branched from `baseline-v6.2` (or latest `maintenance`)
- [ ] Target branch is `maintenance` (NOT `master`)
- [ ] Commits were made from my own GitHub account with clear commit messages
- [ ] No local runtime files committed (`databases/`, `sessions/`)
- [ ] Requested review from Team Leader (Sya)
