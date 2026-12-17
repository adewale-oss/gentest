"""Write a patch of only the changes between two copies of a project.

Usage (PowerShell):
    python make_patch.py ORIGINAL_FOLDER EDITED_FOLDER changes.patch
"""
import difflib
import os
import sys

SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".git"}
SKIP_ENDINGS = (".sqlite3", ".pyc")


def list_files(root):
    found = set()
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(SKIP_ENDINGS):
                continue
            path = os.path.join(folder, name)
            found.add(os.path.relpath(path, root).replace("\\", "/"))
    return found


def read_lines(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().splitlines(keepends=True)
    except FileNotFoundError:
        return []


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    original, edited, output = sys.argv[1], sys.argv[2], sys.argv[3]
    changed = []
    with open(output, "w", encoding="utf-8", newline="\n") as out:
        for rel in sorted(list_files(original) | list_files(edited)):
            old = read_lines(os.path.join(original, rel))
            new = read_lines(os.path.join(edited, rel))
            if old == new:
                continue
            for line in difflib.unified_diff(old, new, "a/" + rel, "b/" + rel):
                out.write(line if line.endswith("\n") else line + "\n")
            changed.append(rel)
    print(f"Wrote {output} with {len(changed)} changed file(s):")
    for rel in changed:
        print("  " + rel)


if __name__ == "__main__":
    main()
