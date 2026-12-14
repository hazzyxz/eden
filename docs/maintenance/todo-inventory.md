# TODO/FIXME Inventory

Made by `python scripts/todo_inventory.py` on 2026-12-14 (commit `44bfc3cf0`).
Every matching line is listed in [todo-inventory.csv](todo-inventory.csv).

## Summary

| Group | Lines | What it is |
|---|---|---|
| marker | 1374 | Real notes left by developers (@ToDo, TODO, FIXME) |
| translation | 145 | Words in translation files, e.g. Spanish "todos" = "all" |
| name/text | 21 | Letters inside a name or string, e.g. `autodoc`, the DRKCM "ToDo" tab |
| **Total** | **1540** | Same search as `todo_fixme_lines` in baseline.json |

Real markers are in **199** files.

## Markers by kind

| Kind | Lines |
|---|---|
| @ToDo | 916 |
| TODO | 442 |
| FIXME | 16 |

## Markers by area

| Area | Lines |
|---|---|
| modules/s3db | 630 |
| modules/core | 391 |
| controllers | 173 |
| modules/templates | 111 |
| other | 69 |

## Top 15 files

| # | File | Markers | FIXME |
|---|---|---|---|
| 1 | `modules/s3db/gis.py` | 66 | 0 |
| 2 | `modules/s3db/req.py` | 59 | 2 |
| 3 | `modules/s3db/hrm.py` | 57 | 5 |
| 4 | `modules/core/gis/base.py` | 54 | 2 |
| 5 | `controllers/gis.py` | 39 | 0 |
| 6 | `modules/core/msg/base.py` | 38 | 0 |
| 7 | `modules/s3db/event.py` | 37 | 0 |
| 8 | `modules/s3db/cap.py` | 36 | 0 |
| 9 | `modules/s3db/pr.py` | 32 | 0 |
| 10 | `modules/s3db/med.py` | 30 | 0 |
| 11 | `controllers/cap.py` | 27 | 0 |
| 12 | `modules/s3db/dvr.py` | 27 | 0 |
| 13 | `modules/s3db/cms.py` | 23 | 0 |
| 14 | `modules/s3db/irs.py` | 23 | 0 |
| 15 | `modules/s3db/org.py` | 23 | 0 |
