"""
Code Rot metrics snapshot for Sahana Eden.

Run from the root of the eden repository:
    python scripts/code_rot_metrics.py             -> docs/maintenance/baseline.json
    python scripts/code_rot_metrics.py after.json  -> docs/maintenance/after.json
"""

import datetime
import json
import os
import platform
import subprocess
import sys

FILES = [
    "modules/s3db/hrm.py",
    "modules/s3db/dvr.py",
    "modules/s3db/pr.py",
    "controllers/default.py",
    "modules/gcm.py",
    "modules/tropo.py",
    "modules/pyparsing.py",
]

# All tracked Python files, except this script (it must not count itself)
PYTHON_FILES = ["*.py", ":(exclude)scripts/code_rot_metrics.py"]


def run(command):
    return subprocess.run(command,
                          capture_output=True,
                          encoding="utf-8",
                          errors="replace",
                          )


def git(*args):
    result = run(["git", *args])
    # git grep returns 1 when nothing matches, which is not an error
    if result.returncode > 1 or (result.returncode == 1 and args[0] != "grep"):
        sys.exit("git failed: %s" % result.stderr)
    return result.stdout.splitlines()


def line_count(path):
    # A removed file counts as 0 lines
    if not os.path.exists(path):
        return 0
    with open(path, "rb") as f:
        return sum(1 for _ in f)


def pyflakes_count(paths):
    check = run([sys.executable, "-m", "pyflakes", "--version"])
    if check.returncode != 0:
        sys.exit("pyflakes is not installed. Run: python -m pip install pyflakes")

    warnings = 0
    # Small batches, because Windows limits the length of a command
    for i in range(0, len(paths), 100):
        result = run([sys.executable, "-m", "pyflakes", *paths[i:i + 100]])
        warnings += len(result.stdout.splitlines())
    return warnings, check.stdout.strip()


def main():
    if not os.path.exists("modules/unit_tests/suite.py"):
        sys.exit("Run this from the root of the eden repository")

    output = sys.argv[1] if len(sys.argv) > 1 else "baseline.json"

    todo = git("grep", "-c", "-i", "-E", "todo|fixme", "--", *PYTHON_FILES)
    s3 = git("grep", "-h", "-E", r"^class S3\w*", "--", *PYTHON_FILES)
    paths = [p for p in git("ls-files", "--", *PYTHON_FILES) if os.path.exists(p)]
    warnings, pyflakes_version = pyflakes_count(paths)

    data = {
        "commit": git("rev-parse", "HEAD")[0],
        "date": datetime.date.today().isoformat(),
        "python": platform.python_version(),
        "pyflakes_version": pyflakes_version,
        "line_counts": {path: line_count(path) for path in FILES},
        "todo_fixme_lines": sum(int(line.rsplit(":", 1)[1]) for line in todo),
        "todo_fixme_files": len(todo),
        "s3_classes": len(s3),
        "python_files": len(paths),
        "pyflakes_warnings": warnings,
    }

    os.makedirs("docs/maintenance", exist_ok=True)
    target = os.path.join("docs", "maintenance", output)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

    print(json.dumps(data, indent=2))
    print("Saved to", target)


if __name__ == "__main__":
    main()