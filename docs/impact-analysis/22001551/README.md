# CR: Block registering a volunteer who is younger than 16

**Student:** Muhamad Hazim (22001551) · **Branch:** `assignment_hazim` · **Repository:** Sahana Eden (web2py)

---

## A1. Describe and classify the CR

**CR:** When a volunteer is added or edited, Sahana Eden should reject the record if the person's date of birth shows they are younger than 16. The minimum age should be a deployment setting (default 16). Issue link: none (self-written CR).

**Classification: Perfective.** It adds a new business rule that users asked for (safeguarding of minors). Today the system has no age rule at all, so nothing is "broken" (not corrective). The platform and environment do not change (not adaptive), and it is not done to prevent a future fault in the code (not preventive).

**What users will notice:** today you can register a 10-year-old as a volunteer at *Volunteers > Create*, and the record saves. The date picker hints at "12+" (`modules/s3db/vol.py:1446`), but you can still type any date. After the change, the form shows *"Volunteers must be at least 16 years old"* and nothing is saved.

---

## A2. Position impact analysis in the maintenance process

In **IEEE 1219**, impact analysis happens in the **Analysis** phase, after *Problem Identification & Classification* and before *Design*. In **ISO/IEC 14764** it belongs to **Problem and Modification Analysis**.

- **Input:** the validated CR above, the Sahana Eden source code, and the deployment settings (`modules/s3cfg.py`). There is no requirements or design document for the volunteer module.
- **Decision it supports:** whether to approve the CR and how to schedule it. For this CR the analysis shows a small code change (3 files) but many entry paths that must be retested: form, CSV import and sync. It also finds two gaps (editing the DOB later, and orphan person rows) that need an extra design decision (B4).

---

## A3. Define the impact sets

| Set | Meaning (my own words) | For this CR |
|---|---|---|
| **SIS**: Starting Impact Set | The parts I expect to change directly, before any analysis. | New `hrm_human_resource_onvalidation` in `hrm.py`, new setting in `s3cfg.py`, DOB date pickers in `vol.py` (B1). |
| **CIS**: Candidate Impact Set | The SIS plus everything that depends on it and *might* be affected. | The SIS plus form saving, import, PersonSelector, person DOB field, vol controllers, sync and templates (B3). |
| **AIS**: Actual Impact Set | What really changes once the CR is implemented. Only known after coding. | Expected: the 3 SIS files plus the person DOB edit path (see DIS). |
| **FPIS**: False Positive Impact Set | Items in the CIS that turn out not to be affected. | The staff DOB widget in `hrm_person_controller` (`hrm.py:8726`). It is only used for staff, not volunteers. |
| **DIS**: Discovered Impact Set | Affected items that the first estimate missed. | Editing a volunteer's DOB on the person tab (`pr_person` has no `onvalidation`), and the orphan person row left by `PersonSelector` (B4). |

---

## A4. Traceability versus dependency analysis

- **Traceability analysis** follows links between artefacts at different levels, such as requirement → design → code → test. It answers: "which code implements this requirement?"
- **Dependency analysis** follows links inside the code itself: calls, data (who reads or writes a field), configuration and inheritance. It answers: "if I change this, what else is affected?"

**I mainly use dependency analysis.** Sahana Eden has no requirements specification or design documents for HRM/volunteers. The Sphinx docs under `docs/source` are mostly empty stubs, and there are no unit tests for `hrm` or `vol` (`modules/unit_tests/s3db/` has only cms, inv, org, pr, proc, req, supply). There is nothing to trace from, so the source code is the only reliable evidence.

---

## B1. Identify the SIS

| # | What changes | File | Why | How I found it |
|---|---|---|---|---|
| S1 | New function `hrm_human_resource_onvalidation(form)`, registered with `onvalidation=` in the `configure("hrm_human_resource", …)` call of class `HRModel` | `modules/s3db/hrm.py:932-953` | Volunteers are rows of table `hrm_human_resource` with `type == 2` (`hrm.py:439`). This table has an `onaccept` but **no** `onvalidation` today, so the rule has nowhere to live yet. | Traced from the UI: *Volunteers > Create* → `controllers/vol.py:53` `volunteer()` → `s3db.vol_volunteer_controller()` (`vol.py:1312`), which filters `FS("type") == 2` on `hrm_human_resource`. |
| S2 | New setting getter `get_hrm_vol_min_age()` (default 16) | `modules/s3cfg.py` (next to `get_hrm_vol_active`, line 4323) | Every Eden setting is read through a getter in `S3Config`. This lets a deployment change or turn off the age. | Keyword search for `get_hrm_vol_` in `s3cfg.py`. |
| S3 | DOB date-picker limit `future_months = -144` (12 years) → `-12 * min_age` | `modules/s3db/vol.py:1446` and `:1647` | The picker comment says "Assume volunteers only between 12-81". It must match the new rule. | grep for `date_of_birth` (Figure 1). |

**Database tables:** `hrm_human_resource` (`type`, `person_id`) and `pr_person` (`date_of_birth`) are **read** only. No schema change, so no migration.

Sketch of S1 (not implemented, because this is analysis only):

```python
def hrm_human_resource_onvalidation(form):
    min_age = current.deployment_settings.get_hrm_vol_min_age()
    if not min_age or form.vars.get("type") != 2:     # only volunteers
        return
    dob = <load pr_person.date_of_birth for form.vars.person_id>
    if dob and dob > current.request.utcnow.date() - relativedelta(years=min_age):
        form.errors.person_id = current.T("Volunteers must be at least %s years old") % min_age
```

---

## B2. Dependency analysis with tools

### Tool 1: grep (data dependency: where `date_of_birth` and volunteer `type == 2` are read and written)

![Figure 1: grep output](fig1-grep-data-dependency.png)

*Figure 1: grep output*

**What it shows:**
- `date_of_birth` is **written** in only two places on the volunteer path: the PersonSelector widget (`core/ui/selectors.py:3028`) and the CSV import (`person.xsl:643`). It is **read** by the HRM JSON lookup and the reports (`hrm.py:859, 897, 1258-1359, 9137`), which only display it.
- Both date pickers I must change (`vol.py:1446, 1647`), and a third one in `hrm.py:8726` that turned out to be staff only (FPIS).
- Volunteer logic (`type == 2`) is spread across `controllers/vol.py`, `vol.py` and `hrm.py`. Any of these screens can create or show volunteers.
- One template (RLPPTM) already adds its own `onvalidation` to `hrm_human_resource` with `add_custom_callback`. This adds to the existing callbacks instead of replacing them, so both checks will run.

### Tool 2: pyan3 (static call graph)

```bash
pyan3 modules/s3db/hrm.py modules/s3db/vol.py --uses --no-defines --colored --grouped --annotated --dot --dot-rankdir LR --root . > ann.dot
# filtered to HRModel.model, hrm_human_resource_* and the vol controllers, then:
dot -Tpng -Gdpi=130 pyan_vol.dot -o fig2-pyan3-call-graph.png
```

![Figure 2: pyan3 call graph](fig2-pyan3-call-graph.png)

*Figure 2: pyan3 call graph (filtered)*

**What it shows:** `HRModel.model` (`hrm.py:99`) wires up all the `hrm_human_resource` callbacks: `hrm_human_resource_onaccept` (6347), `_ondelete` (1373), `_filters` and the represent class. The new `onvalidation` (S1) will hang off the same node. `hrm_human_resource_onaccept` is also called from `hrm_human_resource_site_onaccept` (1441), so it is a level-1 retest item. The vol controllers appear as **separate islands**. pyan3 cannot see that they reach the HR table through the framework (`s3db.<name>` lookup and `crud_controller()`), so I traced those links by hand (B4).

### Tool 3: git log (co-change history)

![Figure 3: git co-change](fig3-git-cochange.png)

*Figure 3: files that changed together with `vol.py`*

**What it shows:** of the 112 commits that touched `modules/s3db/vol.py`, 82 also changed `hrm.py`, 53 changed `pr.py` and 39 changed `s3cfg.py`. This confirms that the three SIS files (hrm, vol, s3cfg) usually change together, and that `pr.py` (the DOB field) is a likely co-change. (`VERSION` is bumped on almost every commit, so I ignore it.)

### Tool 4: AI assistant (Claude Code), used as a helper and checked against the code

**Prompt used:**
> "In Sahana Eden, which code paths create or update an `hrm_human_resource` record with type 2 (volunteer), and does each path run the table's `onvalidation`? Give file paths and line numbers, and say if any path writes the person's date of birth before the check runs."

**Answer (summarised) and how I checked it:**

| AI suggestion | Checked in code | Result |
|---|---|---|
| Form create/update runs `onvalidation` | `core/methods/crud.py:237-238, 886-887` | ✔ correct |
| Import runs `onvalidation` per item | `core/resource/importer.py:1700-1718` | ✔ correct |
| For a **new** person in a CSV import, `person_id` is still empty when the volunteer row is validated, so the check is skipped | `importer.py:1034-1078` (parent ordered first), `:1790-1793` (references resolved, then validate) | ✘ **wrong**: the person is written first and `person_id` is filled in before validation (see B4) |
| PersonSelector creates the person **during field validation**, before `onvalidation` | `core/ui/selectors.py:3040-3044` (`create_person`) | ✔ correct: a rejected volunteer leaves an orphan `pr_person` row |
| RLPPTM template adds its own check through `add_custom_callback` | `templates/RLPPTM/customise/hrm.py:232`, `core/model/datamodel.py:579-601` | ✔ correct: it adds to the existing callbacks, so both checks run |

Items found with the AI are marked **(AI)** in B3.

---

## B3. CIS with ripple levels

| Component | File | Dependency type | Ripple level | How found | Action |
|---|---|---|---|---|---|
| S1 `hrm_human_resource_onvalidation` + registration in `HRModel` | `modules/s3db/hrm.py:932-953` | — | SIS | UI → code trace | **Modify** |
| S2 `get_hrm_vol_min_age()` | `modules/s3cfg.py:~4323` | — | SIS | keyword search | **Modify** |
| S3 DOB date pickers | `modules/s3db/vol.py:1446, 1647` | — | SIS | grep | **Modify** |
| `BasicCRUD` create/update (calls onvalidation) | `modules/core/methods/crud.py:237, 886` | Call | 1 | hand trace **(AI)** | Retest |
| `ImportItem.validate` (calls onvalidation) | `modules/core/resource/importer.py:1700-1718` | Call | 1 | hand trace **(AI)** | Retest |
| `PersonSelector.validate` / `create_person` | `modules/core/ui/selectors.py:2974-3044` | Data | 1 | grep + **(AI)** | Retest (**DIS**: orphan person, B4) |
| `pr_person.date_of_birth` field (edited on the person tab) | `modules/s3db/pr.py:846` | Data | 1 | grep | **Modify** (**DIS**, B4) |
| `hrm_human_resource_onaccept` | `modules/s3db/hrm.py:6347` | Call | 1 | pyan3 | Retest |
| `vol_volunteer_controller`, `vol_person_controller` | `modules/s3db/vol.py:1312, 1477` | Call | 1 | pyan3 + grep | Retest |
| RLPPTM custom onvalidation | `modules/templates/RLPPTM/customise/hrm.py:232` | Configuration | 1 | grep **(AI)** | Retest |
| `hrm.py` and `pr.py` change together with vol | (git history) | Co-change | 1 | git log | Retest |
| `volunteer()`, `person()` web actions | `controllers/vol.py:47-55` | Call | 2 | hand trace | Retest |
| CSV volunteer import (type 2 rows) | `static/formats/s3csv/hrm/person.xsl:643, 764-770` | Data | 2 | grep | Retest (hand-traced, B4) |
| Sync / XML import from other Eden servers | `modules/core/sync/adapters/eden.py` | Call | 2 | hand trace **(AI)** | Retest |
| Staff creation (type 1) must **not** be blocked | `controllers/hrm.py`, `hrm_human_resource_controller` (`hrm.py:8026`) | Call | 2 | grep | Retest |
| Staff DOB date picker | `modules/s3db/hrm.py:8726` | Data | 2 | grep | None (**FPIS**) |

### Ripple graph

![Figure 4: ripple graph](fig4-ripple-graph.png)

*Figure 4: ripple graph from the SIS outward (red = modify, yellow = level 1, green = level 2, grey dashed = false positive)*

---

## B4. Check your estimate

### Hand trace: SIS → level 1 → level 2 (CSV import)

1. **Level 2:** *Volunteers > Import* calls `controllers/vol.py:47` `person()`, which returns `s3db.vol_person_controller()` (`vol.py:1477`). That function sets the CSV stylesheet `("hrm", "person.xsl")` (`vol.py:1834-1835`).
2. `person.xsl:643` maps the CSV column `DOB` to `pr_person.date_of_birth`, and `person.xsl:764-770` creates an `hrm_human_resource` **component** of that person with `type` = 2.
3. **Level 1:** `XMLImporter` builds one `ImportItem` per record. `ImportJob.resolve()` (`importer.py:1034-1078`) puts the **person first** in the import order, because the volunteer row refers to it.
4. When the volunteer item is committed, `_resolve_references()` (`importer.py:1790`) fills in `person_id` with the new person's id. Only then does `validate()` (`:1793` → `:1700-1718`) call the table's `onvalidation`, which is **S1**.
5. **SIS:** S1 can load the DOB through `person_id`, so an under-16 row is rejected and logged as an import error.

**Result:** the import path **is** covered by S1. It stays "retest only". This also disproved the AI's claim in B2 that the import would skip the check.

### Likely false positive (FPIS)
`hrm.py:8726` sets the same kind of DOB date picker with the comment *"Assume volunteers only between 5-120"*, so it looks like part of the change. But it sits in `hrm_person_controller`, which serves the **staff** screens (`controllers/hrm.py:192, 210`). Volunteers use `vol_person_controller` (`controllers/vol.py:49` → `vol.py:1647`) instead. So it does not need to change.

### Items that could be missing (DIS)
- **Editing the DOB later (template/form path):** on *Volunteers > (person) > Basic Details* the form saves `pr_person` only. `pr_person` has no `onvalidation` (the only ones in `pr.py` are at lines 371, 2667, 3658 and 3905, for other tables), so S1 never runs, and an adult volunteer can be edited into a 12-year-old. A matching check is needed on the person form in `vol_person_controller`.
- **Orphan person rows:** PersonSelector is the field validator of `person_id` (`selectors.py:2575-2579`). It calls `create_person` (`selectors.py:3044`) during field validation, **before** S1 runs. If S1 then rejects the volunteer, the new `pr_person` row stays in the database.
- **Existing data:** volunteers already stored who are under 16 will fail S1 on their next edit, even for unrelated fields.

---

## B5. Effort, risk and tool reflection

**Size:**
- **Modify:** 3 SIS components (S1 `hrm.py`, S2 `s3cfg.py`, S3 `vol.py`), plus 1 from the DIS (a DOB check on the volunteer person form in `vol.py`), so about **3 files and ~40 lines**.
- **Retest:** about **10 components**: form create/edit, PersonSelector, import, sync, both vol controllers, onaccept, RLPPTM template, staff creation, and the CSV import with demo data.

**Risk: Medium.** The code change is small, but it adds validation to a core table that is written by forms, CSV import and sync. The DOB can still be changed on the person form without the check (B4), so the SIS alone would give a false sense of safety. Existing under-16 volunteers would be blocked from editing. There are no unit tests for `hrm`/`vol`, so regressions would only show up in manual testing.

| Tool | Strength | Limitation |
|---|---|---|
| **grep** | Fast and finds every text use of a field, including XSL import files and template configs that no Python tool can parse. | Purely textual: no idea of calls or meaning, so it gives false positives (e.g. the staff widget `hrm.py:8726`). |
| **pyan3** | Real static call graph with line numbers; showed every callback wired up in `HRModel.model`. | Cannot follow web2py's dynamic dispatch (`s3db.<name>`, `crud_controller()`, callbacks stored in config), so the controllers showed up as disconnected islands. |
| **git log** | Shows hidden coupling from history: `hrm.py`, `pr.py` and `s3cfg.py` often change with `vol.py`. | Co-change is not dependency: huge cross-module commits (and `VERSION` bumps) add noise. |
| **AI assistant** | Quickly found the indirect paths (import, PersonSelector, sync) that static tools missed. | It made one wrong claim (that CSV import skips the check), so every answer had to be checked against the code. |
