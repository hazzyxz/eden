"""
TODO/FIXME inventory for Sahana Eden.

Lists every line that the baseline metric counts (git grep for "todo|fixme"
in Python files) and puts each line into one of three groups:

    marker       a real note left by a developer (@ToDo, TODO, FIXME)
    translation  a word inside a translation file (Spanish "todos" = "all")
    name/text    the letters appear inside a name or a string ("autodoc",
                 the "ToDo" tab of the DRKCM template)

Run from the root of the eden repository:

    python scripts/todo_inventory.py
        writes docs/maintenance/todo-inventory.md and todo-inventory.csv

    python scripts/todo_inventory.py --issue modules/s3db/hrm.py
        prints a GitHub Issue body with one checkbox per marker in that
        file, linked to the line in the baseline-v6.2 tag
"""

import csv
import datetime
import os
import re
import subprocess
import sys
from collections import Counter

# Same search as scripts/code_rot_metrics.py, so the total matches
# baseline.json. The scripts folder is skipped because the scripts in it
# contain the search words themselves.
SEARCH = ["-i", "-E", "todo|fixme"]
PYTHON_FILES = ["*.py", ":(exclude)scripts/"]

BASELINE = "baseline-v6.2"
REPO_URL = "https://github.com/hazzyxz/eden"
OUTPUT = os.path.join("docs", "maintenance")

# @ToDo in any case, TODO in capitals, FIXME, or a comment starting with "todo"
MARKER = re.compile(r"(?i:@todo)|\bTODO\b|(?i:\bfixme\b)|(?i:#\s*todo\b)")

GROUP_INFO = {
    "marker": "Real notes left by developers (@ToDo, TODO, FIXME)",
    "translation": "Words in translation files, e.g. Spanish \"todos\" = \"all\"",
    "name/text": "Letters inside a name or string, e.g. `autodoc`, the DRKCM \"ToDo\" tab",
}

AREAS = ("modules/s3db", "modules/core", "modules/templates", "controllers")


def grep(rev=None, paths=None):
    """ Return (path, line number, text) for every matching line """

    command = ["git", "grep", "-n", "-I"] + SEARCH
    if rev:
        command.append(rev)
    command += ["--"] + (paths or PYTHON_FILES)

    result = subprocess.run(command,
                            capture_output=True,
                            encoding="utf-8",
                            errors="replace",
                            )
    # git grep returns 1 when nothing matches, which is not an error
    if result.returncode > 1:
        sys.exit("git grep failed: %s" % result.stderr)

    hits = []
    for row in result.stdout.splitlines():
        if rev:
            row = row[len(rev) + 1:]
        path, number, text = row.split(":", 2)
        hits.append((path, int(number), text.strip()))
    return hits


def group(path, text):
    if path.startswith("languages/"):
        return "translation"
    if MARKER.search(text):
        return "marker"
    return "name/text"


def kind(text):
    if re.search(r"(?i)fixme", text):
        return "FIXME"
    if re.search(r"(?i)@todo", text):
        return "@ToDo"
    return "TODO"


def area(path):
    for name in AREAS:
        if path.startswith(name + "/"):
            return name
    return "other"


def short(text, size=120):
    text = text.lstrip("#").strip()
    if len(text) > size:
        text = text[:size - 3] + "..."
    return text


def table(header, rows):
    lines = ["| %s |" % " | ".join(header),
             "|%s" % ("---|" * len(header)),
             ]
    lines += ["| %s |" % " | ".join(str(cell) for cell in row) for row in rows]
    return lines


def write_inventory():

    rows = []
    for path, number, text in grep():
        name = group(path, text)
        rows.append({"file": path,
                     "line": number,
                     "group": name,
                     "kind": kind(text) if name == "marker" else "",
                     "text": short(text),
                     })

    os.makedirs(OUTPUT, exist_ok=True)

    csv_path = os.path.join(OUTPUT, "todo-inventory.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f,
                                fieldnames=["file", "line", "group", "kind", "text"],
                                lineterminator="\n",
                                )
        writer.writeheader()
        writer.writerows(rows)

    markers = [row for row in rows if row["group"] == "marker"]
    groups = Counter(row["group"] for row in rows)
    kinds = Counter(row["kind"] for row in markers)
    areas = Counter(area(row["file"]) for row in markers)
    files = Counter(row["file"] for row in markers)
    fixme = Counter(row["file"] for row in markers if row["kind"] == "FIXME")

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                            capture_output=True,
                            encoding="utf-8",
                            ).stdout.strip()

    md = ["# TODO/FIXME Inventory",
          "",
          "Made by `python scripts/todo_inventory.py` on %s (commit `%s`)." %
          (datetime.date.today().isoformat(), commit),
          "Every matching line is listed in [todo-inventory.csv](todo-inventory.csv).",
          "",
          "## Summary",
          "",
          ]
    md += table(["Group", "Lines", "What it is"],
                [(name, groups[name], GROUP_INFO[name]) for name in GROUP_INFO] +
                [("**Total**", "**%s**" % len(rows),
                  "Same search as `todo_fixme_lines` in baseline.json")])
    md += ["",
           "Real markers are in **%s** files." % len(files),
           "",
           "## Markers by kind",
           "",
           ]
    md += table(["Kind", "Lines"], kinds.most_common())
    md += ["", "## Markers by area", ""]
    md += table(["Area", "Lines"], areas.most_common())
    md += ["", "## Top 15 files", ""]
    md += table(["#", "File", "Markers", "FIXME"],
                [(i, "`%s`" % path, count, fixme[path])
                 for i, (path, count) in enumerate(files.most_common(15), 1)])
    md.append("")

    md_path = os.path.join(OUTPUT, "todo-inventory.md")
    with open(md_path, "w", newline="\n", encoding="utf-8") as f:
        f.write("\n".join(md))

    print("\n".join(md))
    print("Saved %s and %s" % (md_path, csv_path))


def write_issue(path):
    """ Print a GitHub Issue body for one file, using the baseline tag """

    hits = [(number, text) for p, number, text in grep(BASELINE, [path])
            if group(p, text) == "marker"]
    if not hits:
        sys.exit("No markers found in %s at %s" % (path, BASELINE))

    kinds = Counter(kind(text) for _, text in hits)
    summary = ", ".join("%s %s" % (count, name) for name, count in kinds.most_common())

    lines = ["`%s` has **%s** TODO/FIXME markers at `%s` (%s)." %
             (path, len(hits), BASELINE, summary),
             "",
             "Made with `python scripts/todo_inventory.py --issue %s`." % path,
             "Tick a box when the note is fixed, or removed because it is out of date.",
             "",
             ]
    for number, text in hits:
        lines.append("- [ ] [L%s](%s/blob/%s/%s#L%s) `%s`" %
                     (number, REPO_URL, BASELINE, path, number,
                      short(text).replace("`", "'")))
    print("\n".join(lines))


def main():
    if not os.path.exists("modules/unit_tests/suite.py"):
        sys.exit("Run this from the root of the eden repository")

    # Windows consoles default to cp1252, which cannot print every character
    sys.stdout.reconfigure(encoding="utf-8")

    if len(sys.argv) == 3 and sys.argv[1] == "--issue":
        write_issue(sys.argv[2])
    elif len(sys.argv) == 1:
        write_inventory()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
