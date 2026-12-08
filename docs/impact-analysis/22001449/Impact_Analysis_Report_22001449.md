# CR: Block duplicate names for top-level organisations

**Name:** Melissa Nordin\
**Matric number:** 22001449\
**Repository:** Sahana Eden (fork: hazzyxz/eden), branch `assignment_melissa`\
**Screenshots and graphs:** `docs/impact-analysis/22001449/`

Note: line numbers are based on the code in this branch. Items marked [AI] were first suggested by an AI assistant and then checked by me in the code (see B2, Tool 4).

---

## A1. Describe and classify the CR

**CR:** When a user creates or renames a top-level organisation, Sahana Eden should refuse to save it and show "An organisation with this name already exists" if another active (not deleted) top-level organisation already has the same name, ignoring upper or lower case and spaces at the start or end. Branches can still share a name as long as they belong to different parent organisations.

**Issue link:** No issue link. I wrote this CR myself after testing the system.

When I tested the Organizations page, I could save "Testing" and then "testing" three times. So the system accepts names that only differ in case, and even exact duplicates.

![alt text](A1_duplicate_orgs_list.png)

**Classification: Perfective**

I classify this as perfective. From git history, the name field used to have `unique=True`, but it was removed in 2015 (commit `663155209`) because branches can have the same name ("ARC have 3x Wayne County chapters"). So allowing duplicates is how the system is designed now, not a bug. This CR adds a new and narrower rule (only for top-level organisations) to improve data quality. Someone could argue it is corrective because the CSV import already compares top-level names without case, but there is no requirement that says duplicates are not allowed in the form, so I treat it as a new rule.

---

## A2. Position impact analysis in the maintenance process

Based on IEEE 1219, the phases are problem identification, analysis, design, implementation, system testing, acceptance testing and delivery. Impact analysis happens in the **Analysis** phase.

**Input for my CR:**
- The CR itself (block duplicate top-level organisation names)
- The source code, mainly `modules/s3db/org.py`
- Whatever documentation exists (README, code comments, git history)
- My test result from the UI (the screenshot in A1)

**Decision it supports:** whether this CR can be accepted without breaking how Eden already works (branches with the same name, CSV import, user registration), and how much work is needed, meaning what must be changed and what must be retested.

This also follows the steps in Chapter 6: analyse the CR and documentation (SIS), trace potential impacts (CIS), then implement (AIS, DIS, FPIS). This report covers the first two steps.

---

## A3. Define the impact sets

| Set | Meaning | For my CR |
|---|---|---|
| SIS (Starting Impact Set) | This is my first guess and the parts I expect to change directly, found before deeper analysis. | `configure()` of `org_organisation`, a new `org_organisation_onvalidation()`, the `name` field, and the branch part of `prep()` in `org.py`. |
| CIS (Candidate Impact Set) | After tracing and using the tools, this is my full prediction. The SIS plus everything that depends on it after tracing. | The SIS plus the import engine, `org_OrganisationDuplicate`, the branch table, the direct inserts in `auth.py`, unit tests, translations and their callers (see B3). |
| AIS (Actual Impact Set) | What really has to be changed once the change is implemented. Only known afterwards. | Only known after coding. I expect `org.py` (S1, S2, S4) and the unit tests. |
| FPIS (False Positive Impact Set) | Items in the CIS that turn out not to need any change. FPIS = (CIS ∪ DIS) \ AIS. | For example the organisation dropdowns in other modules (`org_organisation_requires`), because they pick by id and are not affected. |
| DIS (Discovered Impact Set) | Items that are affected but were missed in the CIS, found during implementation (AIS − CIS). | For example the CSV stylesheet `static/formats/s3csv/org/organisation.xsl`, which creates branch records during import. |

---

## A4. Traceability versus dependency analysis

Traceability analysis follows links between artefacts like requirements, design, code and tests (horizontal or vertical traceability). It only works well if these documents and links exist.

Dependency analysis looks at the code itself, for example which functions call which (call graph) and which code reads or writes the same data.

For my CR I mainly use **dependency analysis**. The organisation module has no requirements document, design document or traceability matrix. The only documentation is the README, comments in the code and git history. Also my CR is about a rule on `org_organisation.name`, so call and data dependencies are the most useful. I still used a bit of traceability to go from the UI page to the code (see B1).

---

## B1. Identify the SIS

I decided to add the check as an `onvalidation` function instead of a validator on the field. A field validator like `IS_NOT_IN_DB` only sees the name, it is case-sensitive, and it would also block branches with the same name. `onvalidation` can see the whole form. No database change is needed.

| # | Component | Location | Change | How I found it |
|---|---|---|---|---|
| S1 | `configure()` of `org_organisation` | `modules/s3db/org.py` L628-646 | Add `onvalidation = self.org_organisation_onvalidation` | Read the table settings. It has `onaccept` and `ondelete` but no `onvalidation`. grep shows the only `onvalidation` in the file is for branches (L1186). |
| S2 | New `org_organisation_onvalidation()` | `modules/s3db/org.py`, inside `OrgOrganisationModel` (L94), near `org_organisation_onaccept` (L883) | New function: trim and lowercase the name, and reject it if another non-deleted top-level organisation (not itself) has the same name | Copied the idea from `org_branch_onvalidation` (L1186-1205). |
| S3 | `name` field of `org_organisation` | `modules/s3db/org.py` L366-372 | Read by the check (no structure change) | Keyword search. It only has `IS_NOT_EMPTY()` and `IS_LENGTH(128)`. Compare with `org_organisation_type.name`, which has `IS_NOT_IN_DB` (L141). |
| S4 | `prep()` in `org_organisation_controller()` | `modules/s3db/org.py` L7098, branch part L7267-7288 | Set a flag when the organisation is created from the Branch tab [AI] | Traced from the UI. The branch link is saved after the organisation, so without a flag the check would block valid branches. |

**How I found them**

1. Traced from the UI. The Create Organization page URL is `/eden/org/organisation/create`, which goes to `controllers/org.py` `organisation()` (L100), then `s3db.org_organisation_controller()` (`org.py` L7085), then `crud_controller("org", "organisation")` (L7364), which uses the `org_organisation` table.

![alt text](B1_url_trace.png)
![alt text](B1_controller_trace.png)

2. Keyword search with grep for `org_organisation`, `onvalidation` and `IS_NOT_IN_DB`.

![alt text](B1_keyword_search.png)
![alt text](B1_name_field.png)
![alt text](B1_configure_no_onvalidation.png)
![alt text](B1_branch_onvalidation_pattern.png)

3. Read the branch code. The Branch tab is handled in `prep()` when `r.component_name == "branch"` (L7267-7288). Eden sees an organisation as top-level if it has no parent row in `org_organisation_branch` (L1157). This rule is written in `org_update_root_organisation()`: "No parent organisation? => this is the root organisation" (L8353-8361). The hidden field `root_organisation` (L359) is only filled in after saving (L891-898), so the new check cannot use it for a new record.

![alt text](B1_prep_branch_tab.png)
![alt text](B1_top_level_logic.png)

Also, branches are switched off by default (`modules/templates/default/config.py` L833: `#settings.org.branches = True`), so how the rule behaves depends on this setting.

---

## B2. Dependency analysis with tools

### Tool 1: pyan3 (static call graph)

pyan3 could not read `org.py` at first because the file starts with a BOM (`ef bb bf`). I made a clean copy outside the repo and ran pyan3 on that.

![alt text](B2_pyan_setup_bom.png)

Graph 1 starts from `OrgOrganisationModel.model` and shows what the table setup uses: `org_organisation_onaccept`, `org_organisation_ondelete`, `org_OrganisationDuplicate` (import dedup, which calls `identify`, `name_match` and `parent`), `org_organisation_requires` (organisation dropdown used in other modules) and `org_search_ac` (autocomplete). The new `onvalidation` will be next to `onaccept`.

![alt text](B2_pyan_org_model.png)

Graph 2 shows who calls `org_update_root_organisation`. Only `org_branch_onaccept` calls it, so `root_organisation` is only fixed after a branch link is saved. This confirms that the check cannot use it to know if a new organisation is a branch.

![alt text](B2_pyan_root_org.png)

### Tool 2: grep (data dependency)

- Direct inserts that skip validation: `modules/core/aaa/auth.py` L2244 and L2262 (`s3_import_prep`, user CSV import, can also create the parent) and L3378 (`s3_link_to_organisation`, self-registration).
- Two results were false positives: `project.py` L611 (here `otable` is `project_organisation`) and `templates/RLPPTM/controllers.py` L586 (that template is not used, mine is `default`).

![alt text](B2_grep_direct_inserts.png)
![alt text](B2_grep_direct_inserts_2.png)

- CSV import: `modules/core/resource/importer.py` L1622-1718 runs `deduplicate()` first and then the table's `onvalidation`. So the new check also runs during import, but it has to ignore the record that was matched (`id != form.vars.id`). [AI]

![alt text](B2_import_onvalidation.png)

- Tests and translations: `modules/unit_tests/s3db/org.py` (`OrgDeduplicationTests`, L123) imports test organisations, and some branches have the same name under different parents (L125-141). This supports my top-level-only rule, but these tests need to be run again. The new message uses `T()`, so it affects the 47 files in `languages/` (the existing branch message is translated in 16 of them). [AI]

![alt text](B2_grep_tests_languages.png)

### Tool 3: git log and git blame (version history)

- `org.py` has been changed in 542 commits, so it changes a lot.
- `git blame` on L366 shows it was last changed in commit `663155209` (2015), which removed `unique=True` from the name field ("ARC have 3x Wayne County chapters").
- Commit `95aeee69c`: "Org Dedupe should exclude deleted records", which supports checking only active records.
- Co-change: commit `d246dd683` changed `org.py` together with the import engine (`s3import.py`, now `importer.py`) and `unit_tests/s3db/org.py`.

![alt text](B2_git_history.png)

### Tool 4: AI assistant (Claude)

I used an AI assistant to help explain Eden's code and suggest places to check. Example prompts:

> "When I click 'Create Organization', which code actually runs? How do I trace that? … How does Eden know if an organisation is top-level or a branch?"

> "In modules/s3db/org.py (lines 366-372) the organisation name field only checks 'not empty' and 'max 128 characters'… Eden's own import code (org_OrganisationDuplicate, line 8390) allows branches with the same name if they have different parents… so my rule only blocks duplicates among top-level organisations. Is this a sensible choice?"

I also asked it to guide me in using pyan3, grep and git log, and to help with the CIS table and ripple graph. I checked every suggestion with grep, sed, pyan3 or git before adding it. Items that came from the AI are marked [AI] in the CIS table. I also used it to help organise my findings into this report.

---

## B3. Build the CIS with ripple levels

| # | Component | Dependency type | Ripple level | How found | Action |
|---|---|---|---|---|---|
| S1 | `configure()` of `org_organisation`, `org.py` L628-646 | - | 0 (SIS) | Reading code (B1) | Modify |
| S2 | New `org_organisation_onvalidation()`, `org.py` ~L883 | - | 0 (SIS) | Same pattern as `org_branch_onvalidation` L1186 | Modify (new) |
| S3 | `org_organisation.name`, `org.py` L366-372 | - | 0 (SIS) | grep, UI test | Read only (no schema change) |
| S4 | `prep()` branch part, `org.py` L7267-7288 | - | 0 (SIS) | UI to code trace [AI] | Modify |
| 1 | Import engine `validate()`, `core/resource/importer.py` L1622-1718 | Call (calls `onvalidation`) | 1 | grep "Run onvalidation" [AI] | Retest |
| 2 | `org_OrganisationDuplicate`, `org.py` L8390 | Data (reads name), co-change | 1 | pyan3 graph 1, git `d246dd683` | Retest |
| 3 | `org_organisation_branch` table, `org.py` L1157 | Data (check reads parent links) | 1 | Reading code, pyan3 graph 2 | Retest |
| 4 | `org_organisation_onaccept`, `org.py` L883-898 | Call (runs after validation) | 1 | pyan3 graph 1 | Retest |
| 5 | `s3_import_prep`, `core/aaa/auth.py` L2244, L2262 | Data (writes name, skips check) | 1 | grep `otable.insert(` | Modify* / Retest |
| 6 | `s3_link_to_organisation`, `core/aaa/auth.py` L3378 | Data (writes name, skips check) | 1 | grep `otable.insert(` | Modify* / Retest |
| 7 | `org_search_ac` / `org_organisation_requires`, `org.py` L968, L5569 | Data (reads name) | 1 | pyan3 graph 1 | Retest |
| 8 | `modules/unit_tests/s3db/org.py` | Co-change | 1 | grep, git `d246dd683` | Modify (add tests), retest |
| 9 | `languages/*.py` (47 files) | Configuration (new `T()` message) | 1 | grep [AI] | Retest (add translations) |
| 10 | `settings.org.branches`, `templates/default/config.py` L833 | Configuration | 1 | grep [AI] | Retest (on and off) |
| 11 | `org_branch_onaccept`, `org.py` L1208 | Call | 2 | pyan3 graph 2 | Retest |
| 12 | `org_update_root_organisation`, `org.py` L8324 | Call / data (writes `root_organisation`) | 2 | pyan3 graph 2, git blame | Retest |
| 13 | Admin user import, `controllers/admin.py` L384 | Call (uses `s3_import_prep`) | 2 | grep [AI] | Retest |
| 14 | `s3_link_user` (registration), `auth.py` L2975 (call at L2995) | Call (calls `s3_link_to_organisation`) | 2 | grep [AI] | Retest |
| 15 | Organisation dropdowns in other modules (`hrm.py`, `project.py`, `asset.py`, etc.) | Call (use `org_organisation_requires`) | 2 | grep [AI] | Retest |

\* Only modify if the rule should also apply to user CSV import and self-registration. Otherwise I record it as a known gap.

In total there are 4 SIS items (3 to modify) and 15 CIS items, so about 4 to 6 to modify and about 13 to retest.

Ripple graph (red is where the change starts; solid line = data dependency, dashed = call/control dependency, dotted = co-change or configuration):

![alt text](B3_ripple_graph.png)

I drew this graph with Graphviz from a DOT file that I wrote with help from the AI assistant, based on my CIS table.

---

## B4. Check your estimate

### Manual trace (SIS to level 2)

I traced this path by hand:

- S3 `org_organisation.name`
- Level 1: `s3_link_to_organisation()` (`auth.py` L3345). It takes the organisation name the user typed when registering and saves it with `otable.insert()` at L3378. After that it calls `s3db.onaccept(...)`, but it never calls `onvalidation`.
- Level 2: `s3_link_user()` (`auth.py` L2975) calls it at L2995.
- Level 3 (extra): `s3_link_user()` is called from `s3_verify_user()` (L2768), `s3_approve_user()` (L2939) and `core/methods/account.py` L153.

So this confirms the item in my CIS. A duplicate top-level organisation can still be created through self-registration unless this path is also changed.

![alt text](B4_manual_trace.png)

### Likely false positive

The organisation dropdowns in other modules (`org_organisation_requires`, `org.py` L5585). They choose an organisation by id (`IS_ONE_OF(current.db, "org_organisation.id", ...)`) and never create or rename one, so the new check does not affect them. They ended up in my CIS only because the tools saw that they read the name field.

Other false positives I found: `project.py` L611 (different table), `RLPPTM/controllers.py` L586 (template not used), `controllers/admin.py` L115 (the line is commented out), and the `hrm.py` and `pr.py` co-changes, which come from big refactoring commits.

![alt text](B4_false_positive.png)

### Possible DIS

`static/formats/s3csv/org/organisation.xsl`, the CSV stylesheet set at `org.py` L7366. It turns the CSV columns Organisation, Branch, SubBranch and so on into separate `org_organisation` records with parent links. During import, every branch record goes through the new check, but there is no `prep()` branch flag here (that only exists in the web Branch tab). So a valid branch could be blocked if a top-level organisation already has the same name. For example `modules/templates/Logistics/Demo/organisation.csv` has a Branch column. This was not in my CIS because it is an XSL file, not Python, so pyan3 and my grep for `insert(` could not find it.

Other things that might be missing: translated names in `org_organisation_name` (the import dedup checks them, but my rule does not), how `.lower()` handles Unicode (see commit `e7feec057`), and templates that could replace `onvalidation` with `s3db.configure("org_organisation", ...)` (for example `RLP/config.py` L448, which right now only sets `crud_form`).

![alt text](B4_DIS_xsl.png)

---

## B5. Effort, risk and tool reflection

**Size:** 4 components to modify (`configure()`, the new `org_organisation_onvalidation()`, the `prep()` branch flag, and the unit tests), plus 2 optional ones (the direct inserts in `auth.py`). About 13 components need retesting. Using S-Ratio = |AIS| / |CIS|, my estimate is about 4 / 19 = 0.21, so most of the ripple effect is retest only.

**Risk: Medium.**

It is not low because `org.py` is a core file that changes a lot (542 commits) and is used by many modules. The rule needs to know if an organisation is top-level before the branch link is saved, which is a semantic dependency, so valid branches could be blocked wrongly (in the Branch tab and in CSV import through `organisation.xsl`). Existing duplicate records would need to be cleaned up, and the direct inserts in `auth.py` skip the check.

It is not high because there is no database schema change, the code change is small (one function and one line in `configure()`), it is easy to roll back, and there are already unit tests for organisation deduplication.

| Tool | Strength | Limitation |
|---|---|---|
| pyan3 | Draws the call graph automatically. It showed that `root_organisation` is only updated by `org_branch_onaccept`. | Works on one file at a time, failed on the BOM, and misses calls made by the framework (like `get_config` callbacks), so the result is not precise. |
| grep | Searches the whole codebase. It found the direct inserts in `auth.py` that pyan3 missed. | Only matches text, not meaning, so it gave false positives (`project.py` L611, commented line in `admin.py` L115) and it missed the XSL file. |
| git log / blame | Shows why the code is like this (the removal of `unique=True` in commit `663155209`) and which files change together. | Co-change results have a lot of noise, and old commits use old file names (`s3import.py` is now `importer.py`). |
| AI assistant | Helped me understand unfamiliar code quickly and suggested what to check. | It made some mistakes (it misread a code comment and mixed up which `auth.py` lines were for registration), so I had to verify everything myself. |
